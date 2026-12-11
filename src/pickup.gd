extends Node2D
class_name Pickup
## 敌人死亡掉落的道具：护盾 / 全场减速 / 双倍伤害 / 清屏炸弹。

const LIFETIME := 10.0

const TEXTS := {
	"shield": "res://assets/ui/pickup_shield.png",
	"slow": "res://assets/ui/pickup_slow.png",
	"double": "res://assets/ui/pickup_double.png",
	"bomb": "res://assets/ui/pickup_bomb.png",
}

var type := "shield"
var game: Game = null
var life := LIFETIME
var base_y := 0.0
var t := 0.0

@onready var sprite: Sprite2D = $Sprite2D


func setup(kind: String, g: Game) -> void:
	type = kind
	game = g
	sprite.texture = load(TEXTS.get(kind, TEXTS["shield"]))
	base_y = global_position.y


func _physics_process(delta: float) -> void:
	life -= delta
	t += delta
	global_position.y = base_y + sin(t * 4.0) * 4.0
	if life <= 0.0:
		_fade_out()
		return
	var pl := get_tree().get_first_node_in_group("player") as GamePlayer
	if pl != null and is_instance_valid(pl) and global_position.distance_to(pl.global_position) < 28.0:
		if game != null and is_instance_valid(game):
			game.apply_pickup(type)
		queue_free()


func _fade_out() -> void:
	set_physics_process(false)
	var tw := create_tween()
	tw.tween_property(self, "modulate", Color(1, 1, 1, 0), 0.4)
	tw.tween_callback(queue_free)
