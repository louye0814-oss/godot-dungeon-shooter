extends Node2D
class_name GamePlayer

signal died
signal health_changed(current: int, maximum: int)

const SPEED := 260.0
const MAX_HP := 100
const FIRE_COOLDOWN := 0.14
const MARGIN := 20.0
const RADIUS := 14.0

var hp := MAX_HP
var alive := true
var fire_timer := 0.0
var flash_t := 0.0
var hurt_tween: Tween = null
var game: Game = null

@onready var sprite: Sprite2D = $Sprite2D
@onready var muzzle: Node2D = $Muzzle
@onready var muzzle_flash: Sprite2D = $Muzzle/MuzzleFlash
@onready var shield_ring: Sprite2D = $ShieldRing

const bullet_scene := preload("res://src/bullet.tscn")


func _ready() -> void:
	add_to_group("player")
	shield_ring.visible = false
	health_changed.emit(hp, MAX_HP)


func setup(g: Game) -> void:
	game = g


func _physics_process(delta: float) -> void:
	if not alive:
		return

	var dir := _input_vector()
	global_position += dir * SPEED * delta
	_resolve_obstacles()

	var lo := Vector2(64.0, 64.0) + Vector2(MARGIN, MARGIN)
	var hi := Vector2(896.0, 476.0) - Vector2(MARGIN, MARGIN)
	global_position = global_position.clamp(lo, hi)

	var to_mouse := get_global_mouse_position() - global_position
	if to_mouse.length() > 0.001:
		rotation = to_mouse.angle() + PI / 2.0

	fire_timer -= delta
	if Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT) and fire_timer <= 0.0:
		_shoot()

	if flash_t > 0.0:
		flash_t -= delta
		if flash_t <= 0.0:
			muzzle_flash.visible = false

	_tick_shield(delta)


func _tick_shield(delta: float) -> void:
	var active: bool = game != null and is_instance_valid(game) and game.shield_timer > 0.0
	shield_ring.visible = active
	if active:
		shield_ring.rotation += delta * 2.0


func _input_vector() -> Vector2:
	var v := Vector2.ZERO
	if Input.is_key_pressed(KEY_W) or Input.is_key_pressed(KEY_UP):
		v.y -= 1.0
	if Input.is_key_pressed(KEY_S) or Input.is_key_pressed(KEY_DOWN):
		v.y += 1.0
	if Input.is_key_pressed(KEY_A) or Input.is_key_pressed(KEY_LEFT):
		v.x -= 1.0
	if Input.is_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT):
		v.x += 1.0
	if v.length() > 0.0:
		v = v.normalized()
	return v


func _shoot() -> void:
	fire_timer = FIRE_COOLDOWN
	var aim := get_global_mouse_position() - global_position
	if aim.length() < 0.001:
		aim = Vector2.UP
	aim = aim.normalized()
	var b: Bullet = bullet_scene.instantiate()
	get_parent().add_child(b)
	b.global_position = muzzle.global_position
	var dmg := 1
	if game != null and is_instance_valid(game) and game.double_timer > 0.0:
		dmg = 2
	b.setup(aim, dmg, false)
	muzzle_flash.visible = true
	flash_t = 0.05


func take_damage(amount: int) -> void:
	if not alive:
		return
	if game != null and is_instance_valid(game) and game.shield_timer > 0.0:
		return
	hp -= amount
	health_changed.emit(hp, MAX_HP)
	if hp <= 0:
		_die()
		return
	_flash_hurt()


func _flash_hurt() -> void:
	if hurt_tween and hurt_tween.is_valid():
		hurt_tween.kill()
	sprite.modulate = Color(2.0, 0.5, 0.5)
	hurt_tween = create_tween()
	hurt_tween.tween_property(sprite, "modulate", Color.WHITE, 0.12)


func _die() -> void:
	if not alive:
		return
	alive = false
	hide()
	died.emit()


func _resolve_obstacles() -> void:
	for o: Obstacle in get_tree().get_nodes_in_group("obstacles"):
		if not is_instance_valid(o):
			continue
		var r: Rect2 = o.rect.grow(RADIUS)
		var p := global_position
		if r.has_point(p):
			var left: float = p.x - r.position.x
			var right: float = r.end.x - p.x
			var top: float = p.y - r.position.y
			var bottom: float = r.end.y - p.y
			var m: float = minf(minf(left, right), minf(top, bottom))
			if m == left:
				p.x = r.position.x
			elif m == right:
				p.x = r.end.x
			elif m == top:
				p.y = r.position.y
			else:
				p.y = r.end.y
			global_position = p
