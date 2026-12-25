extends SceneTree
## Opens one exported zone as Play does and walks it with nobody watching (scripts/godot_walk.py):
##
##     godot --headless --fixed-fps 60 --path <project> --script res://check.gd -- <task.json>
##
## The task names the zone's .glb, a floor point in each room and the drops a player may walk off.
## The last line printed is "RESULT " and what was found, as JSON. It measures and judges nothing.

## The walking map's voxels, in metres: their width divides the body's radius evenly, and their
## height its own height and stair (1.8 and 0.92). Lower voxels than the width, so the map is at
## most 0.04 m out and claims no rim much over the stair; a stair of the walk check's own 0.914 m
## is at most 23 of them, which is what the body climbs.
## The width is not the finer 0.1 or 0.075: at those Godot warns more often of "edge errors" when it
## joins the map's polygons, and at 0.1 a stair of a good dungeon was left unjoined.
const CELL := 0.15
const CELL_HEIGHT := 0.04
## A way that ends this near the point asked for reaches it.
const REACHED := 1.0
const ARRIVED := 1.5
## The long walk: how near (in plan) a corner of the way is passed, how far under the way counts as
## fallen, and how long the body may stand still before the walk is given up.
const PASSED := 0.25
const FALLEN := 2.0
const STUCK_FRAMES := 180
const STUCK_DISTANCE := 0.2
## Game frames: to land, to wait for the walking map, and the most the whole check may take.
const LANDING := 120
const MAP_PATIENCE := 1200
const MOST_FRAMES := 120000


## The project's own scene script, opening the zone named here instead of the newest one.
class OneZone extends "res://main.gd":
	var zone_file := ""

	func newest_zone() -> String:
		return zone_file


var task: Dictionary
var main: Node3D
var zone: Node3D
var player: CharacterBody3D
var map: RID
## The walking map and all on it, to be freed before the run ends.
var made: Array[RID] = []
var result := {}
var phase := "land"
var frame := 0
var frames := 0
# The long walk.
var way := PackedVector3Array()
var corner := 1
var goal := Vector3.ZERO
var walk_limit := 0
var still_since := Vector3.ZERO


func _initialize() -> void:
	task = JSON.parse_string(FileAccess.get_file_as_string(OS.get_cmdline_user_args()[0]))
	main = (load("res://main.tscn") as PackedScene).instantiate()
	main.set_script(OneZone)
	main.zone_file = task.zone
	root.add_child(main)
	player = main.get_node("Player")


func _physics_process(_delta: float) -> bool:
	frame += 1
	frames += 1
	if frames > MOST_FRAMES:
		return finish("gave up after %d frames in the phase %s" % [MOST_FRAMES, phase])
	match phase:
		"land":
			if frame >= LANDING:
				return look_round()
		"map":
			if NavigationServer3D.map_get_iteration_id(map) > 0 and frame >= 30:
				return ask_the_ways()
			if frame >= MAP_PATIENCE:
				return finish("the walking map never came ready")
		"walk":
			return walk()
	return false


## Print the result and end the run.
func finish(fault := "") -> bool:
	if not fault.is_empty():
		result["fault"] = fault
	for index in range(made.size() - 1, -1, -1):
		NavigationServer3D.free_rid(made[index])
	print("RESULT " + JSON.stringify(result))
	return true


func vector(values: Array) -> Vector3:
	return Vector3(values[0], values[1], values[2])


func listed(point: Vector3) -> Array:
	return [snappedf(point.x, 0.01), snappedf(point.y, 0.01), snappedf(point.z, 0.01)]


## The point under the body's feet.
func feet() -> Vector3:
	return player.global_position + Vector3.DOWN * (body_height() / 2.0)


func body_shape() -> CapsuleShape3D:
	return (player.get_node("Body") as CollisionShape3D).shape as CapsuleShape3D


func body_height() -> float:
	return body_shape().height


## What can be read once the body has landed, then start the walking map.
func look_round() -> bool:
	zone = null
	for child in main.get_children():
		if child is Node3D and child.name != "Player" and not child is Light3D \
				and child.find_children("*", "MeshInstance3D", true, false).size() > 0:
			zone = child
	if zone == null:
		return finish("the zone did not open: " + (main.get_node("Text") as Label).text)
	result["lights"] = zone.find_children("*", "Light3D", true, false).size()
	count_pictures()
	result["on_floor"] = player.is_on_floor()
	result["start"] = listed(feet())
	make_map()
	phase = "map"
	frame = 0
	return false


## Every drawn surface, and those whose material shows no picture.
func count_pictures() -> void:
	var surfaces := 0
	var bare: Array[String] = []
	for node: MeshInstance3D in zone.find_children("*", "MeshInstance3D", true, false):
		for index in node.mesh.get_surface_count():
			surfaces += 1
			var material := node.get_active_material(index) as BaseMaterial3D
			if material == null or material.albedo_texture == null:
				bare.append("%s surface %d" % [node.name, index])
	result["surfaces"] = surfaces
	result["no_picture"] = bare


## A walking map from the zone's solid bodies, for the player's body, with a link down each drop.
func make_map() -> void:
	var mesh := NavigationMesh.new()
	mesh.geometry_parsed_geometry_type = NavigationMesh.PARSED_GEOMETRY_STATIC_COLLIDERS
	mesh.cell_size = CELL
	mesh.cell_height = CELL_HEIGHT
	mesh.agent_radius = body_shape().radius
	mesh.agent_height = body_height()
	# Whole voxels, rounded down, or Godot warns that it rounded them itself.
	mesh.agent_max_climb = floorf(player.STEP / CELL_HEIGHT + 0.001) * CELL_HEIGHT
	mesh.agent_max_slope = rad_to_deg(player.floor_max_angle)
	var source := NavigationMeshSourceGeometryData3D.new()
	NavigationServer3D.parse_source_geometry_data(mesh, source, zone)
	NavigationServer3D.bake_from_source_geometry_data(mesh, source)
	result["map_polygons"] = mesh.get_polygon_count()
	map = NavigationServer3D.map_create()
	NavigationServer3D.map_set_cell_size(map, CELL)
	NavigationServer3D.map_set_cell_height(map, CELL_HEIGHT)
	# Built in step, so the map holds the region and links once it has been built once.
	NavigationServer3D.map_set_use_async_iterations(map, false)
	NavigationServer3D.map_set_active(map, true)
	made.append(map)
	var region := NavigationServer3D.region_create()
	made.append(region)
	NavigationServer3D.region_set_use_async_iterations(region, false)
	NavigationServer3D.region_set_map(region, map)
	NavigationServer3D.region_set_navigation_mesh(region, mesh)
	link_drops()


## The walking map can't step off a ledge, so each drop gets a one-way link from the lip to the
## floor below, where the body can really pass: nothing between the two at the lip's height, and a
## floor under each.
func link_drops() -> void:
	var blocked: Array = []
	for drop in task.drops:
		var lip := floor_under(vector(drop.lip))
		var landing := floor_under(vector(drop.landing))
		var clear := false
		if lip.is_finite() and landing.is_finite():
			var raised := lip + Vector3.UP * (body_height() / 2.0 + 0.1)
			var over := Vector3(landing.x - lip.x, 0.0, landing.z - lip.z)
			clear = not player.test_move(Transform3D(Basis.IDENTITY, raised), over)
		if not clear:
			blocked.append(drop.corridor)
			continue
		var link := NavigationServer3D.link_create()
		made.append(link)
		NavigationServer3D.link_set_map(link, map)
		NavigationServer3D.link_set_bidirectional(link, false)
		NavigationServer3D.link_set_start_position(link, lip)
		NavigationServer3D.link_set_end_position(link, landing)
	result["drops_blocked"] = blocked


## The floor a little above to far below a point; not finite where there is none.
func floor_under(point: Vector3) -> Vector3:
	var query := PhysicsRayQueryParameters3D.create(
		point + Vector3.UP * 0.5, point + Vector3.DOWN * 30.0)
	query.exclude = [player.get_rid()]
	var hit := player.get_world_3d().direct_space_state.intersect_ray(query)
	return hit.position if hit else Vector3.INF


## The way from the body to a point: pulled tight round corners, or, to be walked, through the
## middles of the map's polygons, which keeps a body off the corners and seams a tight way cuts.
func way_to(point: Vector3, to_walk := false) -> PackedVector3Array:
	var query := NavigationPathQueryParameters3D.new()
	query.map = map
	query.start_position = feet()
	query.target_position = point
	# No limit: the engine's own, 4096 polygons, cuts a long way short in a big dungeon.
	query.path_search_max_polygons = 0
	if to_walk:
		query.path_postprocessing = NavigationPathQueryParameters3D.PATH_POSTPROCESSING_EDGECENTERED
	var answer := NavigationPathQueryResult3D.new()
	NavigationServer3D.query_path(query, answer)
	return answer.path


func length_of(path: PackedVector3Array) -> float:
	var total := 0.0
	for index in range(1, path.size()):
		total += path[index - 1].distance_to(path[index])
	return total


## Ask the way to every room's point, then set off for the farthest one reached.
func ask_the_ways() -> bool:
	var rooms := {}
	var farthest := ""
	var farthest_length := 0.0
	for room: String in task.rooms:
		var point := vector(task.rooms[room])
		var path := way_to(point)
		var end := path[-1] if path.size() > 0 else feet()
		var reached := end.distance_to(point) <= REACHED
		rooms[room] = {"reached": reached, "point": listed(point), "way_ends": listed(end),
			"short_by": snappedf(end.distance_to(point), 0.01)}
		if reached and task.expected.has(room) and length_of(path) > farthest_length:
			farthest = room
			farthest_length = length_of(path)
	result["rooms"] = rooms
	if farthest.is_empty():
		return finish()
	goal = vector(task.rooms[farthest])
	way = way_to(goal, true)
	# Twice the time the way takes at a walk, and some to spare.
	walk_limit = int(60.0 * (2.0 * farthest_length / player.WALK + 20.0))
	result["walk"] = {"room": farthest, "length": snappedf(farthest_length, 0.1),
		"arrived": false, "fallen": 0.0}
	still_since = feet()
	press_forward()
	phase = "walk"
	frame = 0
	return false


## Hold W, as a player does: the body moves by the project's own player script.
func press_forward() -> void:
	var key := InputEventKey.new()
	key.physical_keycode = KEY_W
	key.pressed = true
	Input.parse_input_event(key)


## One frame of the long walk: turn to the next corner of the way, and watch for the end.
func walk() -> bool:
	var at := feet()
	var walked: Dictionary = result.walk
	var under := minf(way[corner - 1].y, way[mini(corner, way.size() - 1)].y) - at.y
	walked.fallen = maxf(walked.fallen, snappedf(under, 0.01))
	walked["ended_at"] = listed(at)
	walked["seconds"] = snappedf(frame / 60.0, 0.1)
	if at.distance_to(goal) <= ARRIVED:
		walked.arrived = true
		return finish()
	if under > FALLEN:
		walked["why"] = "fell under the way"
		return finish()
	if frame % STUCK_FRAMES == 0:
		if at.distance_to(still_since) < STUCK_DISTANCE:
			walked["why"] = "stuck, heading for %s" % [listed(way[corner])]
			return finish()
		still_since = at
	if frame > walk_limit:
		walked["why"] = "out of time"
		return finish()
	while corner < way.size() - 1 and in_plan(at, way[corner]) < PASSED:
		corner += 1
	var ahead := way[corner] - at
	player.rotation.y = atan2(-ahead.x, -ahead.z)
	return false


func in_plan(from: Vector3, to: Vector3) -> float:
	return Vector2(from.x - to.x, from.z - to.z).length()
