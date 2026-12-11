extends Node2D
class_name Explosion

func _ready() -> void:
	rotation = randf_range(0.0, TAU)
	scale = Vector2(0.4, 0.4)
	var tw := create_tween()
	tw.set_parallel(true)
	tw.tween_property(self, "scale", Vector2(1.6, 1.6), 0.3)
	tw.tween_property(self, "modulate", Color(1, 1, 1, 0), 0.3)
	tw.chain().tween_callback(queue_free)
