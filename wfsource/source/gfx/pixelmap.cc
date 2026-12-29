#if defined(WF_LIFETIME_DIAGNOSTICS) && !defined(__ANDROID__)
#define GL_GLEXT_PROTOTYPES 1
#endif
//==============================================================================
// pixelmap.cc: rectangle of pixels, either in main memory or video memory
// Copyright ( c ) 1997,1998,1999,2000,2001,2002 World Foundry Group.  
// Part of the World Foundry 3D video game engine/production environment
// for more information about World Foundry, see www.worldfoundry.org
//==============================================================================
// This program is free software; you can redistribute it and/or
// modify it under the terms of the GNU General Public License
// Version 2 as published by the Free Software Foundation
//
// This program is distributed in the hope that it will be useful,
// but WITHOUT ANY WARRANTY; without even the implied warranty of
// MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
// GNU General Public License for more details.
//
// You should have received a copy of the GNU General Public License
// along with this program; if not, write to the Free Software
// Foundation, Inc., 59 Temple Place - Suite 330, Boston, MA  02111-1307, USA.
// or see www.fsf.org

//==============================================================================
// Original Author: Kevin T. Seghetti
//==============================================================================

#include <pigsys/pigsys.hp>
#include <gfx/pixelmap.hp>
#include <gfx/renderer.hp>
#include <hal/hal.h>		// FatalError
#include <cstring>
#include <vector>
#include <cstddef>


#pragma pack( 1 )
struct RGB_pixel
{
	unsigned char r, g, b;
};
#pragma pack( 4 )

//==============================================================================

#include <wf_lifetime_gl.hpp>

PixelMap::PixelMap(int flags, int xSize, int ySize, bool keepPixels, bool compactBinaryAlpha)
{
	assert(flags == MEMORY_VIDEO);

	//assert(xSize == Display::VRAMWidth);
	//assert(ySize == Display::VRAMHeight);

	_flags = flags;
	_xPos = 0;
	_yPos = 0;
	_xSize = xSize;
	_ySize = ySize;

    _parent = NULL;
    _source = NULL;
    _sourceOffset = _sourceSize = 0;
#if SIXTEEN_BIT_VRAM
     _pixelBuffer = new uint16[xSize*ySize];
#else
    _pixelBuffer = keepPixels ? new GLubyte[xSize*ySize*4] : NULL;
#endif		                            // sixteen_bit

    // No GPU texture yet — it is created on the first Load(), which is the
    // only place the pixels exist. Before D4/O3 this ran glGenTextures here
    // unconditionally, so every PixelMap burned a texture name whether or not
    // it ever became a texture.
    _textureHandle = NULL;
    _textureGeneration = 0;
#if SIXTEEN_BIT_VRAM
    _textureFormat = RB_TEX_RGB5;
#else
    _textureFormat = compactBinaryAlpha ? RB_TEX_RGBA5551 : RB_TEX_RGBA8;
#endif
    _mipFiltering = false;
    _mipFilterLevel = 0;
    _uploadedMipLevels = 0;
    _mipSourceInvalidated = false;
    _textureRevision = 0;



	Validate();
    //std::cout << "PixelMap::PixelMap: this = " << *this << std::endl;
}

//=============================================================================

PixelMap::PixelMap(PixelMap& parent,int xPos, int yPos, int xSize, int ySize)
{
	parent.Validate();

	_flags = parent._flags;

	assert(xPos >= 0);
	assert(yPos >= 0);
	assert(xPos <= parent._xSize);
	assert(yPos <= parent._ySize);
	assert(xSize <= parent._xSize);
	assert(ySize <= parent._ySize);
	assert(xPos + xSize <= parent._xSize);
	assert(yPos + ySize <= parent._ySize);

	_xPos = parent._xPos + xPos;
	_yPos = parent._yPos + yPos;

	_xSize = xSize;
	_ySize = ySize;
    _parent = &parent;
    _pixelBuffer = NULL;
    _source = NULL;
    _sourceOffset = _sourceSize = 0;
    // A sub-pixelmap owns no texture; it samples the parent's. This member was
    // previously left UNINITIALISED here, and ~PixelMap then passed the garbage
    // to glDeleteTextures — which silently deletes an unrelated texture if the
    // value happens to name a live one.
    _textureHandle = NULL;
    _textureGeneration = 0;
    _textureFormat = parent._textureFormat;
    _mipFiltering = false;
    _mipFilterLevel = 0;
    _uploadedMipLevels = 0;
    _mipSourceInvalidated = false;
    _textureRevision = 0;
	Validate();
    std::cout << "PixelMap::PixelMap: subpixelmap = " << this << std::endl;
}

//==============================================================================

PixelMap::~PixelMap()
{
    Validate();
    if(_pixelBuffer)
        delete [] _pixelBuffer;
    // NULL-safe by contract, so sub-pixelmaps and CPU-only maps cost nothing.
    DestroyLiveTexture();
}

//==============================================================================

void
PixelMap::DestroyLiveTexture()
{
    // A handle from before a context loss may now be the name of an unrelated
    // texture in the new context (names restart): deleting it would destroy
    // that one. The old object died with its context (or, under the desktop
    // test hook, is deliberately leaked like every other GL name).
    if (_textureHandle && _textureGeneration == RendererBackendGet().TextureGeneration())
        RendererBackendGet().DestroyTexture(_textureHandle);
    _textureHandle = NULL;
}

void
PixelMap::RestoreTextureAfterContextLoss() const
{
    // Only a root video map that has been uploaded owns a texture. Generation 0
    // is a backend that never loses textures (Metal, the headless stub, and the
    // static-mesh recorder, which is the current backend only while baking).
    if (_parent || !_textureHandle || _flags != MEMORY_VIDEO)
        return;
    RendererBackend& backend = RendererBackendGet();
    const unsigned generation = backend.TextureGeneration();
    if (generation == 0 || generation == _textureGeneration)
        return;
    // From _pixelBuffer (kept in step by Load and UpdateRGBA8), or a level
    // page with no copy is read again from its source.
#if !defined(WF_TARGET_IOS) && !defined(WF_TARGET_MACOS)
    // The GL backend's CreateTexture enables GL_DEPTH_TEST and GL_BLEND and
    // leaves the new texture bound (harmless at level load, where it has always
    // run). Here it runs mid-frame, inside a draw that has already set blend
    // and depth for its batch, so that state is put back as it was.
    const GLboolean depth = glIsEnabled(GL_DEPTH_TEST), blend = glIsEnabled(GL_BLEND);
    GLint binding = 0;
    glGetIntegerv(GL_TEXTURE_BINDING_2D, &binding);
#endif
#ifdef WF_LIFETIME_DIAGNOSTICS
    wflifetime::Scope textureOwner(_lifetimeOwner);
#endif
    _textureHandle = backend.CreateTexture(_xSize, _ySize, _textureFormat, _pixelBuffer);
    _textureGeneration = generation;
    _mipFiltering = false;
    _mipFilterLevel = 0;
    _uploadedMipLevels = 0;
    if (!_pixelBuffer && _source) {
        _restoring = true;
        _source->ReloadPixelMap(const_cast<PixelMap&>(*this), _sourceOffset, _sourceSize);
        _restoring = false;
    }
#if !defined(WF_TARGET_IOS) && !defined(WF_TARGET_MACOS)
    if (depth) glEnable(GL_DEPTH_TEST); else glDisable(GL_DEPTH_TEST);
    if (blend) glEnable(GL_BLEND); else glDisable(GL_BLEND);
    glBindTexture(GL_TEXTURE_2D, (GLuint)binding);
#endif
}

//==============================================================================

void
PixelMap::Load(const void* memory, int xSize, int ySize) 
{
    Load(memory, 0, 0, xSize, ySize);
}

//==============================================================================

void
PixelMap::Load(const void* memory, int xOffset, int yOffset, int xSize, int ySize) 
{
    DBSTREAM3( std::cout << "PixelMap::Load: this = " << (void*)this << std::endl; )
//    std::cout << "PixelMap::load: " << xOffset << "," << yOffset << "," << xSize << "," << ySize << std::endl;
//    std::cout << "PixelMap::Load: xSize = " << xSize << ", ySize = " << ySize << std::endl;
//	std::cout << *this << std::endl;
	Validate();
	assert(memory);
    RangeCheck(0,xOffset,_xSize);
    RangeCheck(0,yOffset,_ySize);
	AssertMsg(xOffset+xSize <= _xSize,"xOffset = " << xOffset << ", xSize = " << xSize << ", xOffset+xSize = " << xOffset+xSize << ", _xSize = " << _xSize << "PixelMap:" << *this);
	AssertMsg(yOffset+ySize <= _ySize,"yOffset+ySize = " << yOffset+ySize << ", _ySize = " << _ySize);


     if(_parent)
     {
         //std::cout << "PM::L:calling parent with " << xOffset << "," << _xPos << "," << yOffset << "," << _yPos << "," << xSize << "," << ySize << std::endl;
         _parent->Load(memory,xOffset+_xPos,yOffset+_yPos,xSize,ySize);
         return;             // kts ugly
     }

    if (!_restoring) {
        ++_textureRevision;
        _mipSourceInvalidated = false;
        _uploadedMipLevels = 0;
        if (_mipFiltering && !SetMipFiltering(0, false))
            FatalError("PixelMap::Load: could not disable mip filtering\n");
    }


    psxRECT rect;
    rect.x = _xPos+xOffset;
    rect.y = _yPos+yOffset;
    rect.w = xSize;
    rect.h = ySize;

    uint32 * _p = (uint32 *)memory;
    GLubyte* pPB = _pixelBuffer;

//	std::cout << "loading image into vram:" << rect.x << "," << rect.y << ";" << rect.w << "," << rect.h << std::endl;
	assert(ValidPtr(_p));

	uint16* pixels = (uint16*)_p;

	int x2 = rect.x + rect.w;
	int y2 = rect.y + rect.h;

	assert(rect.x >= 0);
	assert(x2 <= GetXSize());
	assert(rect.y >= 0);
	assert(y2 <= GetYSize());

	static GLubyte strip[256 * 1024];	// no CPU copy: decode here, upload a strip of rows at a time
	const int stripRows = rect.w > 0 ? int(sizeof(strip)) / (rect.w * 4) : 1;
	if(!pPB)
		Upload();	// the slot's texture, made at level load (or again after a loss)
	for ( int y=rect.y; y<y2; ++y )
	{
		for ( int x=rect.x; x<x2; ++x )
		{
            GLubyte* destPixel = pPB ? pPB + ((y*_xSize) + x)*4            // 4 bytes per pixel: R, G, B, A
                                     : strip + (((y - rect.y) % stripRows) * rect.w + (x - rect.x))*4;
#if SIXTEEN_BIT_VRAM
			*destPixel = *pixels;
#else
            assert(destPixel);
			destPixel[0] = ((*pixels >> 10) & 0x1f) << 3;
			destPixel[1] = ((*pixels >> 5) & 0x1f) << 3;
			destPixel[2] = (*pixels & 0x1f) << 3;
            if (_textureFormat == RB_TEX_RGBA5551) {
                destPixel[0] |= destPixel[0] >> 5;
                destPixel[1] |= destPixel[1] >> 5;
                destPixel[2] |= destPixel[2] >> 5;
            }
			if(*pixels == 0x8000)
				destPixel[3] = 255;	// be black
			else if(*pixels == 0)
				destPixel[3] = 0;  	// be transparent
			else if(*pixels & 0x8000)
				destPixel[3] = 128;  	// be semi-transparent
			else
				destPixel[3] = 255;	// be solid
#endif // SIXTEEN_BIT_VRAM
			++pixels;
		}
		const int row = (y - rect.y) % stripRows;
		if(!pPB && _textureHandle && (row == stripRows - 1 || y == y2 - 1) &&
		   !RendererBackendGet().UpdateTextureRGBA8(_textureHandle, _ySize, rect.x, y - row, rect.w, row + 1, strip))
			FatalError("PixelMap::Load: upload into the slot's texture failed\n");
	}

    if(pPB && _flags == MEMORY_VIDEO)
        Upload();
}

void
PixelMap::SetSource(PixelMapSource* source, int32 offset, int32 size)
{
    _source = source;
    _sourceOffset = offset;
    _sourceSize = size;
}

//==============================================================================

void
PixelMap::Upload()
{
    // D4/O3: the upload, the internal format and the sampler policy live behind
    // the RendererBackend seam. A slot's texture is created once, when
    // VideoMemory makes the slot at level load; a later Load (a room change)
    // re-uploads into it, so play never creates a texture. A context loss
    // (generation changed) or no texture yet means create.
    assert(_flags == MEMORY_VIDEO && !_parent);
    RendererBackend& backend = RendererBackendGet();
    if (_textureHandle && _textureGeneration == backend.TextureGeneration())
    {
        if (_pixelBuffer && !backend.UpdateTextureRGBA8(_textureHandle, _ySize, 0, 0, _xSize, _ySize, _pixelBuffer))
            FatalError("PixelMap::Upload: re-upload into the slot's texture failed\n");
        return;
    }
    DestroyLiveTexture();
#ifdef WF_LIFETIME_DIAGNOSTICS
    wflifetime::Scope textureOwner(_lifetimeOwner);
#endif
    _textureHandle = backend.CreateTexture(_xSize, _ySize, _textureFormat, _pixelBuffer);
    _textureGeneration = backend.TextureGeneration();
    // NULL is tolerated, not asserted: a backend with no GPU (the headless
    // stub) legitimately returns it, and the draw path already handles an
    // absent texture.
}

//==============================================================================

bool
PixelMap::UploadMipLevel(const uint16* pixels, int level, int width, int height)
{
    return UploadMipLevelLE(reinterpret_cast<const unsigned char*>(pixels), level, width, height);
}

bool
PixelMap::UploadMipLevelLE(const unsigned char* pixels, int level, int width, int height)
{
    if (_parent || _flags != MEMORY_VIDEO || !_textureHandle || !pixels || level <= 0)
        return false;

    int expectedWidth = _xSize;
    int expectedHeight = _ySize;
    for (int i = 0; i < level; ++i)
    {
        if (expectedWidth == 1 && expectedHeight == 1)
            return false;
        expectedWidth = expectedWidth > 1 ? expectedWidth / 2 : 1;
        expectedHeight = expectedHeight > 1 ? expectedHeight / 2 : 1;
    }
    if (width != expectedWidth || height != expectedHeight)
        return false;

    RestoreTextureAfterContextLoss();
    if (!_textureHandle)
        return false;
    if (level != _uploadedMipLevels + 1)
        return false;
    if (_mipFiltering && !SetMipFiltering(0, false))
        return false;

    const size_t count = static_cast<size_t>(width) * static_cast<size_t>(height);
    std::vector<unsigned char> rgba(count * 4);
    for (size_t i = 0; i < count; ++i)
    {
        const uint16 value = static_cast<uint16>(pixels[i * 2] | (pixels[i * 2 + 1] << 8));
        rgba[i * 4] = ((value >> 10) & 0x1f) << 3;
        rgba[i * 4 + 1] = ((value >> 5) & 0x1f) << 3;
        rgba[i * 4 + 2] = (value & 0x1f) << 3;
        if (_textureFormat == RB_TEX_RGBA5551) {
            rgba[i * 4] |= rgba[i * 4] >> 5;
            rgba[i * 4 + 1] |= rgba[i * 4 + 1] >> 5;
            rgba[i * 4 + 2] |= rgba[i * 4 + 2] >> 5;
        }
        rgba[i * 4 + 3] = value == 0x8000 ? 255 : value == 0 ? 0 :
                          (value & 0x8000) ? 128 : 255;
    }
    if (!RendererBackendGet().UploadTextureMipRGBA8(_textureHandle, level, width, height, rgba.data(), _textureFormat))
        return false;
    _uploadedMipLevels = level;
    return true;
}

bool
PixelMap::SetMipFiltering(int maxLevel, bool enabled)
{
    if (_parent || _flags != MEMORY_VIDEO || !_textureHandle || maxLevel < 0 ||
        (enabled && maxLevel == 0))
        return false;
    RestoreTextureAfterContextLoss();
    if (enabled && maxLevel > _uploadedMipLevels)
        return false;
    if (!RendererBackendGet().SetTextureMipFiltering(_textureHandle, maxLevel, enabled))
        return false;
    _mipFiltering = enabled;
    _mipFilterLevel = enabled ? maxLevel : 0;
    return true;
}

void
PixelMap::DisableMipLevels()
{
    if (_parent) {
        _parent->DisableMipLevels();
        return;
    }
    if (_mipFiltering)
        SetMipFiltering(0, false);
    _uploadedMipLevels = 0;
}

//==============================================================================

bool
PixelMap::UpdateRGBA8(int x, int y, int width, int height, const unsigned char* pixels)
{
    Validate();
    if (!pixels || width <= 0 || height <= 0 || x < 0 || y < 0 ||
        x + width > _xSize || y + height > _ySize)
        return false;
    if (_parent)
        return _parent->UpdateRGBA8(_xPos + x, _yPos + y, width, height, pixels);
    if (_flags != MEMORY_VIDEO)
        return false;
    if (!_pixelBuffer)
    {
        // A page updated by code keeps a copy from now on, so a restore keeps its newest frame.
        if (!_source)
            FatalError("PixelMap::UpdateRGBA8: a page with no CPU copy has no source\n");
        _pixelBuffer = new GLubyte[_xSize*_ySize*4];
        _restoring = true;
        _source->ReloadPixelMap(*this, _sourceOffset, _sourceSize);
        _restoring = false;
    }

    // PixelMap's resident buffer is RGBA8 in this build. Keep the CPU image in
    // step with the GPU so a lost GL context can recreate the newest fire frame.
    for (int row = 0; row < height; ++row)
        std::memcpy(_pixelBuffer + ((y + row) * _xSize + x) * 4,
                    pixels + row * width * 4, (size_t)width * 4);
    if (!_textureHandle)
        return false;
    if (_textureFormat == RB_TEX_RGBA5551) {
        bool partialAlpha = false;
        for (int i = 0; i < width * height; ++i)
            partialAlpha |= pixels[i * 4 + 3] != 0 && pixels[i * 4 + 3] != 255;
        if (partialAlpha) {
            RendererBackendGet().EndFrame();
            _textureFormat = RB_TEX_RGBA8;
            _mipSourceInvalidated = true;
            ++_textureRevision;
            DestroyLiveTexture();
            Upload();
            return _textureHandle != NULL;
        }
    }
    // After a context loss the old name is dead; re-creating from the buffer
    // (which already holds these rows) also uploads this update.
    RestoreTextureAfterContextLoss();
    if (_mipFiltering && !SetMipFiltering(0, false))
        return false;
    _uploadedMipLevels = 0;
    _mipSourceInvalidated = true;
    ++_textureRevision;
    return RendererBackendGet().UpdateTextureRGBA8(_textureHandle, _ySize, x, y, width, height, pixels);
}

//==============================================================================

#if DO_IOSTREAMS

std::ostream&
operator << ( std::ostream& s, const PixelMap& p )
{
	s << "PixelMap: " << std::endl;
	s << "  xPos : " << p._xPos << std::endl;
	s << "  yPos : " << p._yPos << std::endl;
	s << "  xSize: " << p._xSize << std::endl;
	s << "  ySize: " << p._ySize << std::endl;
	s << "  flags: " << p._flags;
	return s;
}

#endif // DO_IOSTREAMS

//==============================================================================
