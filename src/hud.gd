extends CanvasLayer
class_name HUD

signal start_pressed

var health_bar: ProgressBar
var health_label: Label
var level_label: Label
var score_label: Label
var high_score_label: Label
var time_label: Label
var effects_label: Label
var banner_label: Label
var banner_tween: Tween

var overlay: Control
var title_label: Label
var subtitle_label: Label
var hs_label: Label
var start_button: Button


func _ready() -> void:
	_build_game_ui()
	_build_banner()
	_build_overlay()


func _build_game_ui() -> void:
	health_bar = ProgressBar.new()
	health_bar.max_value = 100.0
	health_bar.value = 100.0
	health_bar.show_percentage = false
	health_bar.position = Vector2(16, 16)
	health_bar.size = Vector2(200, 18)
	var bg := StyleBoxFlat.new()
	bg.bg_color = Color(0.08, 0.08, 0.1, 0.85)
	bg.set_corner_radius_all(4)
	var fill := StyleBoxFlat.new()
	fill.bg_color = Color(0.92, 0.22, 0.28, 1.0)
	fill.set_corner_radius_all(4)
	health_bar.add_theme_stylebox_override("background", bg)
	health_bar.add_theme_stylebox_override("fill", fill)
	add_child(health_bar)

	health_label = Label.new()
	health_label.text = "生命 100 / 100"
	health_label.position = Vector2(16, 38)
	health_label.add_theme_font_size_override("font_size", 16)
	health_label.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.6))
	health_label.add_theme_constant_override("outline_size", 3)
	add_child(health_label)

	effects_label = Label.new()
	effects_label.text = ""
	effects_label.position = Vector2(16, 62)
	effects_label.add_theme_font_size_override("font_size", 14)
	effects_label.add_theme_color_override("font_color", Color(0.6, 0.9, 1.0))
	effects_label.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.6))
	effects_label.add_theme_constant_override("outline_size", 3)
	add_child(effects_label)

	level_label = Label.new()
	level_label.text = "第 1 / 5 关"
	level_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	level_label.add_theme_font_size_override("font_size", 22)
	level_label.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.7))
	level_label.add_theme_constant_override("outline_size", 4)
	level_label.position = Vector2(960 / 2 - 100, 14)
	level_label.size = Vector2(200, 30)
	add_child(level_label)

	score_label = Label.new()
	score_label.text = "得分 0"
	score_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	score_label.add_theme_font_size_override("font_size", 20)
	score_label.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.6))
	score_label.add_theme_constant_override("outline_size", 3)
	score_label.position = Vector2(960 - 16 - 240, 16)
	score_label.size = Vector2(240, 26)
	add_child(score_label)

	high_score_label = Label.new()
	high_score_label.text = "最高分 0"
	high_score_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	high_score_label.add_theme_font_size_override("font_size", 16)
	high_score_label.add_theme_color_override("font_color", Color(1.0, 0.85, 0.4))
	high_score_label.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.6))
	high_score_label.add_theme_constant_override("outline_size", 3)
	high_score_label.position = Vector2(960 - 16 - 240, 44)
	high_score_label.size = Vector2(240, 24)
	add_child(high_score_label)

	time_label = Label.new()
	time_label.text = "时间 00:00"
	time_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	time_label.add_theme_font_size_override("font_size", 20)
	time_label.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.6))
	time_label.add_theme_constant_override("outline_size", 3)
	time_label.position = Vector2(960 - 16 - 240, 70)
	time_label.size = Vector2(240, 26)
	add_child(time_label)


func _build_banner() -> void:
	banner_label = Label.new()
	banner_label.visible = false
	banner_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	banner_label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	banner_label.add_theme_font_size_override("font_size", 44)
	banner_label.add_theme_color_override("font_color", Color(1.0, 0.85, 0.3))
	banner_label.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.8))
	banner_label.add_theme_constant_override("outline_size", 6)
	banner_label.position = Vector2(960 / 2 - 320, 130)
	banner_label.size = Vector2(640, 60)
	add_child(banner_label)


func _build_overlay() -> void:
	overlay = Control.new()
	overlay.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(overlay)

	var dim := ColorRect.new()
	dim.color = Color(0.0, 0.0, 0.0, 0.7)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	overlay.add_child(dim)

	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	overlay.add_child(center)

	var vbox := VBoxContainer.new()
	vbox.add_theme_constant_override("separation", 18)
	vbox.alignment = BoxContainer.ALIGNMENT_CENTER
	center.add_child(vbox)

	title_label = Label.new()
	title_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title_label.add_theme_font_size_override("font_size", 56)
	title_label.add_theme_color_override("font_color", Color(0.95, 0.85, 0.4))
	title_label.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.8))
	title_label.add_theme_constant_override("outline_size", 8)
	vbox.add_child(title_label)

	subtitle_label = Label.new()
	subtitle_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	subtitle_label.add_theme_font_size_override("font_size", 19)
	subtitle_label.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.7))
	subtitle_label.add_theme_constant_override("outline_size", 4)
	vbox.add_child(subtitle_label)

	hs_label = Label.new()
	hs_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	hs_label.add_theme_font_size_override("font_size", 18)
	hs_label.add_theme_color_override("font_color", Color(1.0, 0.85, 0.4))
	vbox.add_child(hs_label)

	start_button = _make_button("开始游戏")
	start_button.pressed.connect(func() -> void: start_pressed.emit())
	vbox.add_child(start_button)


func _make_button(text: String) -> Button:
	var b := Button.new()
	b.text = text
	b.custom_minimum_size = Vector2(240, 54)
	b.add_theme_font_size_override("font_size", 24)
	var normal := StyleBoxFlat.new()
	normal.bg_color = Color(0.18, 0.22, 0.32, 1.0)
	normal.border_color = Color(0.5, 0.7, 1.0, 0.9)
	normal.set_border_width_all(2)
	normal.set_corner_radius_all(8)
	normal.content_margin_left = 24.0
	normal.content_margin_right = 24.0
	var hover: StyleBoxFlat = normal.duplicate()
	hover.bg_color = Color(0.26, 0.32, 0.46, 1.0)
	var pressed: StyleBoxFlat = normal.duplicate()
	pressed.bg_color = Color(0.12, 0.15, 0.22, 1.0)
	b.add_theme_stylebox_override("normal", normal)
	b.add_theme_stylebox_override("hover", hover)
	b.add_theme_stylebox_override("pressed", pressed)
	b.add_theme_stylebox_override("focus", normal)
	return b


func set_health(current: int, maximum: int) -> void:
	health_bar.max_value = maximum
	health_bar.value = current
	health_label.text = "生命 %d / %d" % [current, maximum]


func set_score(value: int) -> void:
	score_label.text = "得分 %d" % value


func set_high_score(value: int) -> void:
	high_score_label.text = "最高分 %d" % value
	hs_label.text = "最高分 %d" % value


func set_time(seconds: float) -> void:
	time_label.text = "时间 %s" % _format_time(seconds)


func set_level(n: int, total: int) -> void:
	level_label.text = "第 %d / %d 关" % [n, total]


func set_effects(text: String) -> void:
	effects_label.text = text


func show_menu(high_score: int) -> void:
	overlay.visible = true
	title_label.text = "地牢枪火"
	subtitle_label.text = "俯视角 Roguelite 射击\nWASD / 方向键移动 · 鼠标瞄准 · 左键射击"
	hs_label.text = "最高分 %d" % high_score
	start_button.text = "开始游戏"
	start_button.visible = true


func show_game_over(score: int, time_seconds: float, high_score: int, victory: bool) -> void:
	overlay.visible = true
	if victory:
		title_label.text = "通关！"
		subtitle_label.text = "你击穿了 5 层地牢！\n最终得分 %d · 存活 %s" % [score, _format_time(time_seconds)]
	else:
		title_label.text = "游戏结束"
		subtitle_label.text = "得分 %d · 存活 %s" % [score, _format_time(time_seconds)]
	hs_label.text = "最高分 %d" % high_score
	start_button.text = "重新开始"
	start_button.visible = true


func hide_overlay() -> void:
	overlay.visible = false


func show_banner(text: String) -> void:
	banner_label.text = text
	banner_label.modulate = Color(1, 1, 1, 0)
	banner_label.visible = true
	if banner_tween and banner_tween.is_valid():
		banner_tween.kill()
	banner_tween = create_tween()
	banner_tween.tween_property(banner_label, "modulate", Color.WHITE, 0.15)
	banner_tween.tween_interval(1.0)
	banner_tween.tween_property(banner_label, "modulate", Color(1, 1, 1, 0), 0.4)
	banner_tween.tween_callback(func() -> void: banner_label.visible = false)


func _format_time(seconds: float) -> String:
	var total := int(seconds)
	var mm := int(total / 60.0)
	var ss := total % 60
	return "%02d:%02d" % [mm, ss]
