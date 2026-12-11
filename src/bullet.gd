extends Node2D
class_name Bullet

const SPEED := 700.0
const LIFETIME := 1.6
const HIT_RADIUS := 20.0

var vel := Vector2.ZERO
var life := LIFETIME
var damage := 1
var from_enemy := false


func setup(dir: Vector2, dmg: int = 1, enemy: bool = false) -> void:
	vel = dir.normalized() * SPEED
	rotation = dir.angle()
	damage = dmg
	from_enemy = enemy


func _physics_process(delta: float) -> void:
	global_position += vel * delta
	life -= delta
	if life <= 0.0:
		queue_free()
		return
	# 障碍物阻挡子弹
	for o: Obstacle in get_tree().get_nodes_in_group("obstacles"):
		if is_instance_valid(o) and o.rect.grow(2.0).has_point(global_position):
			queue_free()
			return

	if from_enemy:
		var pl := get_tree().get_first_node_in_group("player") as GamePlayer
		if pl != null and is_instance_valid(pl) and global_position.distance_to(pl.global_position) < HIT_RADIUS:
			pl.take_damage(damage)
			queue_free()
			return
	else:
		for e in get_tree().get_nodes_in_group("enemies"):
			if is_instance_valid(e) and global_position.distance_to(e.global_position) < HIT_RADIUS + e.radius:
				e.take_damage(damage)
				queue_free()
				return
