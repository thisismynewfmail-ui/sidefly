shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled, ambient_light_disabled, fog_disabled;
// Walls, floors, everything that stays where it is.
#define PLACE
#include "night_body.gdshaderinc"
