// Desktop GL observation only. Run with LD_PRELOAD and redirect stderr.
// cc -shared -fPIC -O2 trace.c -o trace.so -ldl -lcrypto -lGL
#define _GNU_SOURCE
#define GL_GLEXT_PROTOTYPES
#include <GL/gl.h>
#include <dlfcn.h>
#include <stdio.h>
#include <openssl/sha.h>
static GLuint vao;
static int frame;
static void digest(const void *data, size_t len) {
    unsigned char sha[SHA256_DIGEST_LENGTH];
    SHA256(data, len, sha);
    for (int i=0; i<SHA256_DIGEST_LENGTH; ++i) fprintf(stderr,"%02x",sha[i]);
}
void glClear(GLbitfield bits) {
    if (bits & GL_DEPTH_BUFFER_BIT) ++frame;
    ((void (*)(GLbitfield))dlsym(RTLD_NEXT,"glClear"))(bits);
}
void glBindVertexArray(GLuint name) {
    vao=name;
    ((PFNGLBINDVERTEXARRAYPROC)dlsym(RTLD_NEXT,"glBindVertexArray"))(name);
}
void glUniformMatrix4fv(GLint loc, GLsizei count, GLboolean transpose, const GLfloat *m) {
    if (loc>=0 && count>0) {
        fprintf(stderr,"MATRIX %d %d %d ",frame,loc,count);
        digest(m,64*count);
        fputc('\n',stderr);
    }
    ((PFNGLUNIFORMMATRIX4FVPROC)dlsym(RTLD_NEXT,"glUniformMatrix4fv"))(loc,count,transpose,m);
}
void glBufferData(GLenum target, GLsizeiptr size, const void *data, GLenum usage) {
    if (target==GL_ELEMENT_ARRAY_BUFFER && data && size>0) {
        GLint vbo=0, program=0, slot=0;
        glGetVertexAttribiv(0,GL_VERTEX_ATTRIB_ARRAY_BUFFER_BINDING,&vbo);
        glGetIntegerv(GL_CURRENT_PROGRAM,&program);
        GLint loc=glGetUniformLocation(program,"u_slotVertices");
        if (loc>=0) glGetUniformiv(program,loc,&slot);
        GLint texture=0;
        glGetIntegerv(GL_TEXTURE_BINDING_2D, &texture);
        fprintf(stderr,"STATE %d %u %d %d",frame,vao,program,texture);
        const char *fields[]={"u_lighting","u_use_tex","u_alpha_cutout","u_static_compact"};
        for (int i=0; i<4; ++i) {
            GLint v=-1, uniform=glGetUniformLocation(program,fields[i]);
            if (uniform>=0) glGetUniformiv(program,uniform,&v);
            fprintf(stderr," %d",v);
        }
        fputc('\n',stderr);
        fprintf(stderr,"PAGE %d %d %d\n",frame,vbo,slot);
        fprintf(stderr,"INDEX %d %u %ld ",frame,vao,(long)size);
        digest(data,size);
        fputc('\n',stderr);
    }
    ((PFNGLBUFFERDATAPROC)dlsym(RTLD_NEXT,"glBufferData"))(target,size,data,usage);
}
