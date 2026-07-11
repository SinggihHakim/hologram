#version 330

in vec3 v_world_pos;
out vec4 f_color;

uniform vec4 Color;
uniform float Time;

void main() {
    // Make the bounding cube lines significantly brighter and less transparent
    vec4 base_color = Color;
    
    // Subtle slow moving scanline
    float scanline = sin(v_world_pos.y * 10.0 - Time * 2.5) * 0.15 + 0.85;
    
    // Increased RGB scaling (1.5x) and increased alpha multiplier (0.8) for maximum visibility
    f_color = vec4(base_color.rgb * 1.5, base_color.a * 0.8 * scanline);
}
