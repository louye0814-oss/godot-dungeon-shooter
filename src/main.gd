extends Node2D
class_name Game

const ARENA := Rect2(64, 64, 832, 412)
const ARENA_CENTER := Vector2(480, 270)

enum State { MENU, PLAYING, GAMEOVER }

# 关卡难度曲线（PRD）：刷怪间隔 / 血量倍率 / 移速倍率 / 障碍物密度 / Boss
const LEVELS := [
	{"spawn": 3.0, "hp": 1.0, "speed": 1.0, "density": 0.05, "boss": false},
	{"spawn": 2.2, "hp": 1.3, "speed": 1.1, "density": 0.10, "boss": false},
	{"spawn": 1.6, "hp": 1.7, "speed": 1.2, "density": 0.15, "boss": true},
	{"spawn": 1.2, "hp": 2.2, "speed": 1.3, "density": 0.20, "boss": false},
	{"spawn": 0.9, "hp": 2.8, "speed": 1.5, "density": 0.25, "boss": true},
]
const LEVEL_DURATION := 22.0
const PICKUP_CHANCE := 0.12
const OBSTACLE_SIZE := 48.0

var state: int = State.MENU
var player: GamePlayer = null
var score := 0
var high_score := 0
var elapsed := 0.0

var level := 0
var level_timer := LEVEL_DURATION
var boss_phase := false
var spawn_timer := 0.0

# 道具计时器（秒）
var shield_timer := 0.0
var slow_timer := 0.0
var double_timer := 0.0

var shake_amp := 0.0
var rng := RandomNumberGenerator.new()

@onready var world: Node2D = $World
@onready var obstacles: Node2D = $Obstacles
@onready var hud: HUD = $HUD
@onready var camera: Camera2D = $Camera2D

const player_scene := preload("res://src/player.tscn")
const enemy_scene := preload("res://src/enemy.tscn")
const explosion_scene := preload("res://src/explosion.tscn")
const pickup_scene := preload("res://src/pickup.tscn")


func _ready() -> void:
	add_to_group("game")
	rng.randomize()
	high_score = SaveData.load_high_score()
	_build_walls()
	hud.set_high_score(high_score)
	hud.show_menu(high_score)
	hud.start_pressed.connect(_start_game)


func _input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		if event.keycode == KEY_ENTER or event.keycode == KEY_SPACE or event.keycode == KEY_KP_ENTER:
			if state == State.MENU or state == State.GAMEOVER:
				_start_game()


func _process(delta: float) -> void:
	if state != State.PLAYING:
		return
	elapsed += delta
	_tick_powerups(delta)
	_tick_level(delta)
	_tick_shake(delta)
	hud.set_time(elapsed)
	hud.set_effects(_effects_text())


func _tick_powerups(delta: float) -> void:
	shield_timer = maxf(0.0, shield_timer - delta)
	slow_timer = maxf(0.0, slow_timer - delta)
	double_timer = maxf(0.0, double_timer - delta)


func _tick_level(delta: float) -> void:
	if not boss_phase:
		level_timer -= delta
		if level_timer <= 0.0:
			if LEVELS[level]["boss"]:
				_spawn_boss()
			else:
				_advance_level()

	spawn_timer -= delta
	if spawn_timer <= 0.0:
		spawn_timer = _spawn_interval()
		_spawn_enemy()


func _spawn_interval() -> float:
	var v: float = LEVELS[level]["spawn"]
	if boss_phase:
		v *= 1.6
	return v


func _start_game() -> void:
	_clear_world()
	state = State.PLAYING
	score = 0
	elapsed = 0.0
	level = 0
	level_timer = LEVEL_DURATION
	boss_phase = false
	spawn_timer = 0.6
	shield_timer = 0.0
	slow_timer = 0.0
	double_timer = 0.0
	shake_amp = 0.0
	camera.offset = Vector2.ZERO
	hud.hide_overlay()
	hud.set_score(0)
	hud.set_time(0.0)
	hud.set_level(1, LEVELS.size())
	hud.set_effects("")
	_build_obstacles(LEVELS[0]["density"])
	_spawn_player()
	hud.show_banner("第 1 关")


func _advance_level() -> void:
	level += 1
	boss_phase = false
	if level >= LEVELS.size():
		_victory()
		return
	level_timer = LEVEL_DURATION
	spawn_timer = 1.0
	_build_obstacles(LEVELS[level]["density"])
	hud.set_level(level + 1, LEVELS.size())
	hud.show_banner("第 %d 关" % (level + 1))


func _victory() -> void:
	state = State.GAMEOVER
	_finish_game(true)


func _finish_game(victory: bool) -> void:
	if score > high_score:
		high_score = score
		SaveData.save_high_score(high_score)
	hud.set_high_score(high_score)
	hud.show_game_over(score, elapsed, high_score, victory)


func _clear_world() -> void:
	for child in world.get_children():
		child.queue_free()
	for child in obstacles.get_children():
		child.queue_free()


func _spawn_player() -> void:
	player = player_scene.instantiate()
	world.add_child(player)
	player.global_position = ARENA_CENTER
	player.setup(self)
	player.health_changed.connect(_on_health_changed)
	player.died.connect(_on_player_died)
	_on_health_changed(player.hp, player.MAX_HP)


func _spawn_enemy() -> void:
	if player == null or not is_instance_valid(player):
		return
	_spawn_enemy_of_type(_pick_enemy_type())


func _pick_enemy_type() -> String:
	var roll := rng.randf()
	if level >= 3 and roll < 0.12:
		return "elite"
	if level >= 1 and roll < 0.30:
		return "shooter"
	return "grunt"


func _spawn_boss() -> void:
	boss_phase = true
	_spawn_enemy_of_type("boss")
	hud.show_banner("BOSS 来袭！")
	_shake(7.0)


func _spawn_enemy_of_type(kind: String) -> Enemy:
	var e: Enemy = enemy_scene.instantiate()
	world.add_child(e)
	var cfg: Dictionary = LEVELS[level]
	e.configure(player, self, kind, cfg["hp"], cfg["speed"])
	e.global_position = _random_spawn_position()
	e.died.connect(func(pos: Vector2) -> void: _on_enemy_died(e, pos))
	return e


func _random_spawn_position() -> Vector2:
	for _i in 24:
		var p := Vector2(
			rng.randf_range(ARENA.position.x + 28.0, ARENA.end.x - 28.0),
			rng.randf_range(ARENA.position.y + 28.0, ARENA.end.y - 28.0)
		)
		if player == null or not is_instance_valid(player) or p.distance_to(player.global_position) > 200.0:
			if not _point_in_obstacle(p):
				return p
	return ARENA_CENTER


func _point_in_obstacle(p: Vector2) -> bool:
	for o: Obstacle in get_tree().get_nodes_in_group("obstacles"):
		if is_instance_valid(o) and o.rect.grow(8.0).has_point(p):
			return true
	return false


func _on_health_changed(current: int, maximum: int) -> void:
	hud.set_health(current, maximum)


func _on_player_died() -> void:
	state = State.GAMEOVER
	_spawn_explosion(player.global_position)
	_shake(10.0)
	_finish_game(false)


func _on_enemy_died(e: Enemy, pos: Vector2) -> void:
	score += e.score_value
	hud.set_score(score)
	_spawn_explosion(pos)
	if e.is_boss:
		_shake(9.0)
		_maybe_drop_pickup(pos, true)
		if boss_phase:
			_advance_level()
	else:
		_shake(0.8)
		_maybe_drop_pickup(pos, false)


func _spawn_explosion(pos: Vector2) -> void:
	var ex := explosion_scene.instantiate()
	world.add_child(ex)
	ex.global_position = pos


func _maybe_drop_pickup(pos: Vector2, boss: bool) -> void:
	var chance := 1.0 if boss else PICKUP_CHANCE
	if rng.randf() > chance:
		return
	var types := ["shield", "slow", "double", "bomb"]
	var t: String = types[rng.randi_range(0, types.size() - 1)]
	var p: Pickup = pickup_scene.instantiate()
	world.add_child(p)
	p.global_position = pos
	p.setup(t, self)


func apply_pickup(type: String) -> void:
	match type:
		"shield":
			shield_timer = 3.0
		"slow":
			slow_timer = 5.0
		"double":
			double_timer = 8.0
		"bomb":
			_detonate_bomb()
	hud.show_banner(_pickup_name(type) + "！")


func _pickup_name(type: String) -> String:
	match type:
		"shield":
			return "护盾激活"
		"slow":
			return "全场减速"
		"double":
			return "双倍伤害"
		"bomb":
			return "清屏炸弹"
	return "道具"


func _detonate_bomb() -> void:
	for e in get_tree().get_nodes_in_group("enemies"):
		if is_instance_valid(e):
			e.take_damage(9999)
	_shake(14.0)


func _effects_text() -> String:
	var parts: Array[String] = []
	if shield_timer > 0.0:
		parts.append("护盾 %.1fs" % shield_timer)
	if slow_timer > 0.0:
		parts.append("减速 %.1fs" % slow_timer)
	if double_timer > 0.0:
		parts.append("双倍 %.1fs" % double_timer)
	return " · ".join(parts)


func _shake(intensity: float) -> void:
	shake_amp = maxf(shake_amp, intensity)


func _tick_shake(delta: float) -> void:
	if shake_amp > 0.0:
		camera.offset = Vector2(rng.randf_range(-1.0, 1.0), rng.randf_range(-1.0, 1.0)) * shake_amp
		shake_amp = maxf(0.0, shake_amp - 40.0 * delta)
		if shake_amp <= 0.0:
			camera.offset = Vector2.ZERO


func _build_walls() -> void:
	var tex: Texture2D = load("res://assets/backgrounds/wall_tile.png")
	for x in range(0, 960, 64):
		_add_wall(tex, Vector2(x + 32.0, 32.0))
		_add_wall(tex, Vector2(x + 32.0, 540.0 - 32.0))
	for y in range(64, 540 - 64, 64):
		_add_wall(tex, Vector2(32.0, y + 32.0))
		_add_wall(tex, Vector2(960.0 - 32.0, y + 32.0))


func _add_wall(tex: Texture2D, pos: Vector2) -> void:
	var s := Sprite2D.new()
	s.texture = tex
	s.position = pos
	add_child(s)


func _build_obstacles(density: float) -> void:
	for child in obstacles.get_children():
		child.queue_free()
	var area := ARENA.size.x * ARENA.size.y
	var count := int(round(area * density / (OBSTACLE_SIZE * OBSTACLE_SIZE)))
	var tex: Texture2D = load("res://assets/backgrounds/crate.png")
	var placed := 0
	var attempts := 0
	while placed < count and attempts < count * 40:
		attempts += 1
		var sz := OBSTACLE_SIZE * rng.randf_range(0.8, 1.3)
		var p := Vector2(
			rng.randf_range(ARENA.position.x + 40.0, ARENA.end.x - 40.0 - sz),
			rng.randf_range(ARENA.position.y + 40.0, ARENA.end.y - 40.0 - sz)
		)
		var rect := Rect2(p, Vector2(sz, sz))
		if rect.get_center().distance_to(ARENA_CENTER) < 130.0:
			continue
		if _rect_overlaps_obstacle(rect):
			continue
		_add_obstacle(tex, rect)
		placed += 1


func _rect_overlaps_obstacle(rect: Rect2) -> bool:
	for o: Obstacle in get_tree().get_nodes_in_group("obstacles"):
		if is_instance_valid(o) and o.rect.grow(26.0).intersects(rect):
			return true
	return false


func _add_obstacle(tex: Texture2D, rect: Rect2) -> void:
	var n := Obstacle.new()
	n.add_to_group("obstacles")
	n.rect = rect
	obstacles.add_child(n)
	var s := Sprite2D.new()
	s.texture = tex
	s.position = rect.get_center()
	s.scale = rect.size / tex.get_size()
	n.add_child(s)
