extends RefCounted
class_name SaveData
## 本地最高分存档：Web 端走 localStorage，桌面端走 user:// 文件。

const KEY := "dg_high_score"


static func load_high_score() -> int:
	if OS.has_feature("web"):
		var v = JavaScriptBridge.eval("localStorage.getItem('%s') || '0'" % KEY, true)
		return int(str(v).strip_edges())
	if FileAccess.file_exists("user://highscore.save"):
		var f := FileAccess.open("user://highscore.save", FileAccess.READ)
		if f != null:
			return int(f.get_as_text().strip_edges())
	return 0


static func save_high_score(score: int) -> void:
	if OS.has_feature("web"):
		JavaScriptBridge.eval("localStorage.setItem('%s', '%d')" % [KEY, score], true)
	else:
		var f := FileAccess.open("user://highscore.save", FileAccess.WRITE)
		if f != null:
			f.store_string(str(score))
