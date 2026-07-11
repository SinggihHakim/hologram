#version 330

in vec3 in_vert;
uniform mat4 Model;
uniform mat4 View;
uniform mat4 Projection;

out vec3 v_world_pos;

void main() {
    vec4 world_pos = Model * vec4(in_vert, 1.0);
    v_world_pos = world_pos.xyz;
    gl_Position = Projection * View * world_pos;
}
