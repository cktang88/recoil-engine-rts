#version 150 compatibility
uniform mat4 invView;
out vec3 N;
out vec3 eye;
out vec2 uv;
out vec3 localPos;
void main(){
    vec4 pos=gl_ModelViewMatrix*gl_Vertex;
    N=normalize(mat3(invView)*gl_NormalMatrix*gl_Normal);
    eye=mat3(invView)*(-pos.xyz);
    uv=gl_MultiTexCoord0.st;
    localPos=gl_Vertex.xyz;
    gl_Position=gl_ProjectionMatrix*pos;
}
