#version 150 compatibility
uniform mat4 invView;
uniform vec3 cameraPos;
uniform vec4 hitMotion; // lateral displacement xz, hull center y, inverse height
out vec3 N;
out vec3 eye;
out vec2 uv;
out vec3 localPos;
out float accessLight;
void main(){
    vec4 pos=gl_ModelViewMatrix*gl_Vertex;
    N=normalize(mat3(invView)*gl_NormalMatrix*gl_Normal);
    eye=mat3(invView)*(-pos.xyz);
    // A damped shove above the suspension, anchored at the feet. Only
    // displace the rendered mesh, leaving aim, collision and pathing alone.
    float load=smoothstep(-.42,.28,(cameraPos.y-eye.y-hitMotion.z)*hitMotion.w);
    vec3 delta=vec3(hitMotion.x,-.19*length(hitMotion.xy),hitMotion.y)*load;
    pos.xyz+=delta*mat3(invView);
    eye-=delta;
    uv=gl_MultiTexCoord0.st;
    // Decode bind-pose ambient visibility before interpolation. The base
    // V coordinate stays in the high bits for the native material fallback.
    accessLight=fract(uv.y*4096.);
    uv.y=(floor(uv.y*4096.)+.5)/4096.;
    localPos=gl_Vertex.xyz;
    gl_Position=gl_ProjectionMatrix*pos;
}
