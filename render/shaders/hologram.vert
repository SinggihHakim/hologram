#version 330

in vec3 in_vert;
in vec3 in_normal;
in vec2 in_texcoord;

uniform mat4 Model;
uniform mat4 View;
uniform mat4 Projection;

out vec3 v_local_pos;
out vec3 v_world_pos;
out vec3 v_normal;
out vec2 v_texcoord;

void main() {
    v_local_pos = in_vert;
    vec4 world_pos = Model * vec4(in_vert, 1.0);
    v_world_pos = world_pos.xyz;
    v_normal = normalize(mat3(Model) * in_normal);
    v_texcoord = in_texcoord;
    gl_Position = Projection * View * world_pos;
}
