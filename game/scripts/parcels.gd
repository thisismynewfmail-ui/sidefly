class_name Parcels
extends RefCounted
## In the browser the city arrives in parcels. The first holds the title, Boxtown and whatever is always on screen; the page
## brings the others while the game is already running (game/web/shell.html, tools/build_web.sh). Anywhere else everything
## is there from the start and nothing here does anything.

const LIST := ["mixtape", "market", "harbour", "clockworks", "skyhook", "fortune", "loft", "night", "night2"]

static var _here := {}
static var _page: JavaScriptObject = null


## The page around the game, or null.
static func page() -> JavaScriptObject:
	if _page == null and OS.has_feature("web"):
		_page = JavaScriptBridge.get_interface("parAvion")
	return _page


## Is this district (or "fortune", Madame Crease with everything she owns, or "loft", what is above the sky) unpacked? If not, it is asked for.
static func here(id: String) -> bool:
	if not OS.has_feature("web") or not LIST.has(id) or _here.has(id):
		return true
	var f := "/parcels/%s.pck" % id
	if FileAccess.file_exists(f):
		if ProjectSettings.load_resource_pack(f, false):
			_here[id] = true
			return true
	if page():
		_page.want(id)
	return false


## 0..1
static func share(id: String) -> float:
	return float(_page.share(id)) if page() else 1.0


## Next time this one comes along with the first load.
static func keep(id: String) -> void:
	if page():
		_page.keep(id)


## How far the game is with its own preparations, 0..1.
static func warm(share_: float) -> void:
	if page():
		_page.warm(share_)


static func ready() -> void:
	if page():
		_page.ready()
