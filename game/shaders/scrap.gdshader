shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled, ambient_light_disabled, fog_disabled;
// Everything cut from card, tin, cloth and glass. Colour comes from the mesh, texture from the material sheet,
// light from two baked atlases that are recoloured here, live.

#include "scrap_body.gdshaderinc"
