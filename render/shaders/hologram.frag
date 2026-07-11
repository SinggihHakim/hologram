#version 330

in vec3 v_local_pos;
in vec3 v_world_pos;
in vec3 v_normal;
in vec2 v_texcoord;

out vec4 f_color;

uniform vec4 Color;
uniform float Time;
uniform vec3 CameraPosition;
uniform float BuildProgress;  // 0.0 to 1.0
uniform bool GlowMode;        // True for fuzzy bloom shell pass
uniform float SlideProgress;  // 0.0 to 1.0 during transitions

void main() {
    float norm_y = (v_local_pos.y / 0.35) * 0.5 + 0.5;
    
    if (norm_y > BuildProgress) {
        discard;
    }
    
    vec3 N = normalize(v_normal);
    vec3 V = normalize(CameraPosition - v_world_pos);
    
    // Fresnel / Rim lighting
    float rim = 1.0 - max(dot(N, V), 0.0);
    float fresnel = pow(rim, 3.0);
    
    // Moving scanline effect
    float scanline = sin(v_world_pos.y * 40.0 - Time * 8.0) * 0.25 + 0.75;
    
    // Slow pulse
    float pulse = sin(Time * 3.0) * 0.1 + 0.9;
    
    // Laser scanning build line effect (bright glowing line at boundary)
    float build_line = smoothstep(0.03, 0.0, abs(norm_y - BuildProgress));
    
    // Calculate chromatic horizontal glitch distortion during transitions
    float glitch = 0.0;
    if (SlideProgress < 1.0) {
        // Fast oscillating sine wave glitch
        glitch = sin(v_world_pos.y * 140.0 + Time * 70.0) * 0.035 * sin(SlideProgress * 3.14159);
    }
    
    vec2 distorted_tex = vec2(v_texcoord.x + glitch, v_texcoord.y);
    
    if (GlowMode) {
        // --- Pass A: Soft Emissive Bloom Glow Envelope ---
        float glow_fresnel = pow(rim, 1.8); 
        // Increased alpha multiplier from 0.45 to 0.75 for a much thicker glow
        float final_a = Color.a * (glow_fresnel * 1.5 + 0.1) * 0.75 * scanline * pulse + build_line * 0.5;
        
        // Slightly shift color towards red/purple if glitching to simulate signal noise
        vec3 glow_color = Color.rgb;
        if (SlideProgress < 1.0) {
            glow_color.r += 0.15;
            glow_color.g -= 0.1;
        }
        
        // Increased brightness scale multiplier to 3.0
        f_color = vec4(glow_color * 3.0, final_a);
    } else {
        // --- Pass B: Sharp Inner Core ---
        // Procedural grid lines (latitude & longitude) using glitched coordinates
        float grid_x = smoothstep(0.02, 0.0, abs(sin(distorted_tex.x * 12.0 * 3.14159)));
        float grid_y = smoothstep(0.04, 0.0, abs(sin(distorted_tex.y * 6.0 * 3.14159)));
        float grid = max(grid_x, grid_y) * 0.5;
        
        // Boost core brightness (multiplier to 3.0 for rim and 2.0 for grid, base 0.5)
        vec3 final_rgb = Color.rgb * (fresnel * 3.0 + grid * 1.8 + 0.5) + Color.rgb * build_line * 3.0;
        
        // Increased opacity base from 0.3 to 0.55 for a more solid, bright look
        float final_a = Color.a * (fresnel * 1.2 + grid * 1.0 + 0.55) * scanline * pulse + build_line * 1.0;
        
        // Apply chromatic color splitting during glitch transitions
        if (SlideProgress < 1.0) {
            final_rgb.r += 0.2;
            final_rgb.g -= 0.15;
        }
        
        f_color = vec4(final_rgb, final_a);
    }
}
