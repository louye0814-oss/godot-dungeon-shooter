extends Node2D
class_name Enemy

signal died(pos: Vector2)

const MARGIN := 16.0
const CONTACT_ATTACK_INTERVAL := 0.7
const RANGED_RANGE := 300.0

# 基础属性（会再乘关卡倍率）
var type := "grunt"
var is_boss := false
var hp := 3
var max_hp := 3
var speed := 110.0
var contact_damage := 10
var score_value := 10
var ranged := false
var fire_interval := 1.6
var radius := 14.0

var player: GamePlayer = null
var game: Game = null
var dead := false
var attack_cd := 0.0
var fire_cd := 0.0
var arena := Rect2(64, 64, 832, 412)

@onready var sprite: Sprite2D = $Sprite2D

const bullet_scene := preload("res://src/bullet.tscn")


func _ready() -> void:
	add_to_group("enemies")


func configure(p: GamePlayer, g: Game, kind: String, hp_mult: float, speed_mult: float) -> void:
	player = p
	game = g
	type = kind
	match kind:
		"shooter":
			hp = 2
			speed = 95.0
			contact_damage = 8
			score_value = 15
			ranged = true
			sprite.texture = load("res://assets/enemies/shooter.png")
		"elite":
			hp = 8
			speed = 88.0
			contact_damage = 15
			score_value = 40
			sprite.texture = load("res://assets/enemies/elite.png")
		"boss":
			hp = 60
			speed = 60.0
			contact_damage = 20
			score_value = 250
			ranged = true
			fire_interval = 1.2
			is_boss = true
			sprite.texture = load("res://assets/enemies/boss.png")
		_:
			hp = 3
			speed = 110.0
			contact_damage = 10
			score_value = 10
			sprite.texture = load("res://assets/enemies/grunt.png")
	hp = maxi(1, int(round(hp * hp_mult)))
	max_hp = hp
	speed *= speed_mult
	if is_boss:
		scale = Vector2(1.35, 1.35)
		radius = 30.0
	elif type == "elite":
		scale = Vector2(1.25, 1.25)
		radius = 18.0
	else:
		radius = 14.0


func take_damage(amount: int) -> void:
	if dead:
		return
	hp -= amount
	_spawn_hit_spark()
	if hp <= 0:
		_die()
		return
	sprite.modulate = Color(1.6, 0.5, 0.5)
	var tw := create_tween()
	tw.tween_property(sprite, "modulate", Color.WHITE, 0.12)


func _die() -> void:
	if dead:
		return
	dead = true
	died.emit(global_position)
	queue_free()


func _physics_process(delta: float) -> void:
	if dead or player == null or not is_instance_valid(player):
		return
	var spd := speed
	if game != null and is_instance_valid(game) and game.slow_timer > 0.0:
		spd *= 0.4
	attack_cd -= delta
	fire_cd -= delta

	var to_player := player.global_position - global_position
	var dist := to_player.length()
	var dir := to_player.normalized() if dist > 0.001 else Vector2.ZERO

	if ranged and dist < RANGED_RANGE:
		# 保持距离的射手：太近后撤，太远逼近
		if dist < 150.0:
			global_position -= dir * spd * delta
		elif dist > 210.0:
			global_position += dir * spd * delta
		if fire_cd <= 0.0:
			fire_cd = fire_interval
			_fire(dir)
	else:
		global_position += dir * spd * delta

	_resolve_obstacles()
	global_position = global_position.clamp(
		arena.position + Vector2(MARGIN, MARGIN),
		arena.end - Vector2(MARGIN, MARGIN)
	)
	rotation = to_player.angle() + PI / 2.0

	if dist < radius + 16.0 and attack_cd <= 0.0:
		attack_cd = CONTACT_ATTACK_INTERVAL
		player.take_damage(contact_damage)


func _fire(dir: Vector2) -> void:
	if dir.length() < 0.001:
		return
	var b: Bullet = bullet_scene.instantiate()
	get_parent().add_child(b)
	b.global_position = global_position
	b.setup(dir, 10, true)


func _spawn_hit_spark() -> void:
	var s := Sprite2D.new()
	s.texture = load("res://assets/effects/muzzle_flash.png")
	s.global_position = global_position + Vector2(randf_range(-6.0, 6.0), randf_range(-6.0, 6.0))
	s.scale = Vector2(0.5, 0.5)
	s.rotation = randf_range(0.0, TAU)
	get_parent().add_child(s)
	var tw := s.create_tween()
	tw.set_parallel(true)
	tw.tween_property(s, "scale", Vector2(1.1, 1.1), 0.15)
	tw.tween_property(s, "modulate", Color(1, 1, 1, 0), 0.15)
	tw.chain().tween_callback(s.queue_free)


func _resolve_obstacles() -> void:
	for o: Obstacle in get_tree().get_nodes_in_group("obstacles"):
		if not is_instance_valid(o):
			continue
		var r: Rect2 = o.rect.grow(radius)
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
