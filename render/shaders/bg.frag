#version 330

uniform sampler2D Texture;
in vec2 v_texcoord;
out vec4 f_color;

void main() {
    vec4 tex = texture(Texture, v_texcoord);
    
    // Dim the background by 30% (keep natural colors, set brightness to 70%)
    f_color = vec4(tex.rgb * 0.14, 1.0);
}
