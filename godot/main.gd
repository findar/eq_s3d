extends Node3D
## Puts the newest .glb of the zones folder into the scene and the player at its start.
## The editor's importer makes the walls solid (the file's "collision-colonly" mesh), so a file
## is copied into the folder before Play, not loaded from elsewhere.

const ZONES := "res://zones"
const KEYS := "WASD walk, mouse look, Space jump, Shift run, F fly, R back to the start, Esc free the mouse"

@onready var player: CharacterBody3D = $Player
@onready var text: Label = $Text


func _ready() -> void:
	var path := newest_zone()
	if path.is_empty():
		stop("No zone to walk. Copy an exported .glb into the project's zones folder, then press Play again.")
		return
	var packed: PackedScene = null
	if ResourceLoader.exists(path):
		packed = load(path) as PackedScene
	if packed == null:
		stop("Godot hasn't imported %s yet. Click the editor's window, wait for the import, then press Play again." % path)
		return
	var zone := packed.instantiate()
	add_child(zone)
	# The mine's start is the player's place in main.tscn; every export marks its own.
	var start := zone.find_child("safe_point", true, false) as Node3D
	if start != null:
		player.global_position = start.global_position
	player.start = player.global_position
	if zone.find_children("*", "Light3D", true, false).is_empty():
		add_daylight()
	text.text = "%s\n%s" % [path.get_file(), KEYS]


func newest_zone() -> String:
	var newest := ""
	var newest_time := -1
	for file in DirAccess.get_files_at(ZONES):
		if file.get_extension().to_lower() != "glb":
			continue
		var path := ZONES.path_join(file)
		var time := FileAccess.get_modified_time(path)
		if time > newest_time:
			newest = path
			newest_time = time
	return newest


func stop(why: String) -> void:
	text.text = why
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	player.set_physics_process(false)


## An export with no lights of its own (open ground) would be black.
func add_daylight() -> void:
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-50, 30, 0)
	add_child(sun)
	$WorldEnvironment.environment.background_color = Color(0.5, 0.65, 0.8)
	$WorldEnvironment.environment.ambient_light_energy = 0.5
