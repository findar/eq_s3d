extends CharacterBody3D
## A person 1.8 m tall: walk, run, jump, and step up stairs. F flies through walls, to look round.

const WALK := 5.0
const RUN := 12.0
const JUMP := 5.0
const LOOK := 0.0025
## The tallest stair a stride climbs, in metres. The zone's own walk check lets a player up 3 u,
## 0.914 m, so our stairs and basin rims stay under this.
const STEP := 0.92
## Falling this far below the start puts the player back on it.
const LOST := 200.0

var start := Vector3.ZERO
var flying := false

@onready var camera: Camera3D = $Camera3D


func _ready() -> void:
	start = global_position
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	elif event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		rotate_y(-event.relative.x * LOOK)
		camera.rotation.x = clampf(camera.rotation.x - event.relative.y * LOOK, -1.5, 1.5)
	elif event is InputEventKey and event.pressed and not event.echo:
		match event.physical_keycode:
			KEY_ESCAPE:
				Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
			KEY_F:
				flying = not flying
				velocity = Vector3.ZERO
			KEY_R:
				go_to_start()


func _physics_process(delta: float) -> void:
	var keys := Vector3(
		held(KEY_D) - held(KEY_A), 0.0, held(KEY_S) - held(KEY_W)).normalized()
	var speed := RUN if Input.is_physical_key_pressed(KEY_SHIFT) else WALK
	if flying:
		global_position += camera.global_basis * keys * speed * 2.0 * delta
		return
	var move := global_basis * keys * speed
	velocity.x = move.x
	velocity.z = move.z
	if not is_on_floor():
		velocity += get_gravity() * delta
	elif Input.is_physical_key_pressed(KEY_SPACE):
		velocity.y = JUMP
	else:
		climb_stair(Vector3(move.x, 0.0, move.z) * delta)
	move_and_slide()
	if global_position.y < start.y - LOST:
		go_to_start()


func held(key: Key) -> float:
	return 1.0 if Input.is_physical_key_pressed(key) else 0.0


func go_to_start() -> void:
	global_position = start
	velocity = Vector3.ZERO
	flying = false


## Lift the player onto a stair in the way: blocked here, free a step higher (or as high as a low
## roof lets the body rise), and a floor there flat enough to stand on. A wall stays a wall.
func climb_stair(stride: Vector3) -> void:
	var hit := KinematicCollision3D.new()
	if stride.is_zero_approx() or not test_move(global_transform, stride, hit):
		return
	if hit.get_normal().angle_to(Vector3.UP) <= floor_max_angle:
		return  # a slope: walking takes it
	var up := Vector3.UP * STEP
	# Reach past the stair's edge, so the capsule's round foot lands on its top.
	var reach := stride.normalized() * maxf(stride.length(), 0.15)
	var roof := KinematicCollision3D.new()
	if test_move(global_transform, up, roof):
		up = Vector3.UP * maxf(roof.get_travel().y, 0.0)
	var raised := global_transform.translated(up)
	if test_move(raised, reach):
		return
	var floor_hit := KinematicCollision3D.new()
	if not test_move(raised.translated(reach), -up, floor_hit):
		return
	if floor_hit.get_normal().angle_to(Vector3.UP) > floor_max_angle:
		return
	var rise := up.y + floor_hit.get_travel().y
	if rise > 0.01:
		global_position += Vector3.UP * (rise + 0.01)
