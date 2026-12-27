shader_type spatial;
render_mode unshaded, blend_mix, cull_back, depth_draw_never, shadows_disabled, ambient_light_disabled, fog_disabled;
// What is printed on it: the same light as the board below, laid over it.
#define PLACE
#define PRINTED
#include "night_body.gdshaderinc"
