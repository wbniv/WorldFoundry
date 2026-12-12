//============================================================================
// texture.cc: texture map loaders
// Copyright (c) 1997,1999,2000,2001 World Foundry Group.  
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

//============================================================================
// Original Author: Kevin T. Seghetti
//=============================================================================

#include <pigsys/pigsys.hp>
#include <hal/hal.h>
#include <gfx/texture.hp>
#include <asset/diskrange.hp>
#include <algorithm>
#include <cstdint>
#include <gfx/pixelmap.hp>
#include <iff/iffread.hp>
#include <streams/binstrm.hp>
#include <hal/diskfile.hp>
#include <cstdint>
#include <vector>


//=============================================================================

#pragma pack( 1 )
typedef struct
    {
#if 0
    char IDLength;
    char ColorMapType;
    char ImageType;
	int16 CMapStart;
	int16 CMapLength;
    char CMapDepth;
    int16 XOffset;
    int16 YOffset;
#else
	char foo[12];
#endif
    int16 Width;
    int16 Height;
    char PixelDepth;
    char ImageDescriptor;
    } TGA_HEADER;
#pragma pack()

//-----------------------------------------------------------------------------
// load tga from disk into video memory

void
LoadTexture(binistream& texturestream, PixelMap& map)
{
//	cout << "reading " << sizeof(TGA_HEADER) << " bytes " << endl;

	TGA_HEADER header;
	texturestream.read((char*)&header,sizeof(TGA_HEADER));
#pragma message ("KTS: add lots of tga validation here, for now assumes 16 bit uncompressed")
//	cout << "header.Width " << header.Width << ", header.Height " << header.Height << " bytes " << endl;
//	cout << "reading " << header.Width*header.Height*2 << " bytes " << endl;
	int width = header.Width;
	int height = header.Height;

	// The size comes from level data and PixelMap::Load writes width x height pixels
	// into the slot's buffer, so this check must hold in every build. It used to be a
	// RangeCheckExclusive, which a no-assertions (Release) build compiles away: a 512²
	// texture in a default 256² slot then wrote past the buffer and corrupted the heap,
	// surfacing only at exit as "free(): invalid pointer" in ~VideoMemory.
	if(width < 0 || height < 0 || width > map.GetXSize() || height > map.GetYSize())
	{
		char error[256];
		snprintf(error, sizeof(error),
			"LoadTexture: %dx%d texture does not fit its %dx%d VRAM slot; "
			"launch with larger --vram-slot-width/height or --vram-perm-width/height\n",
			width, height, map.GetXSize(), map.GetYSize());
		AssertMsg(0, error);
		FatalError(error);
	}

	const void* buffer = texturestream.GetMemoryPtr(width * height * 2);
   assert(buffer);

		// kts hack, image needs to be long word aligned on disk
	int16* from = (int16*)buffer;
	int16* to = (int16*)((char*)buffer-2);
	for(int index=0;index < (width*height);++index)
	{
		*to++ = *from++;
	}

	buffer = (char*)buffer-2;
	assert(ValidPtr(buffer));
	map.Load(buffer,width, height);
//	HALLmalloc.Free(buffer,width*height*2);
}

//-----------------------------------------------------------------------------
// load tga from disk into video memory

void
LoadTexture(IFFChunkIter& textureIter, PixelMap& map)
{
   int size = textureIter.BytesLeft();
   const char* buffer = textureIter.GetMemoryPtr(size);
   binistream textureStream((void*)buffer,size);
   LoadTexture(textureStream,map);
}

bool
LoadTextureMip(const void* data, size_t size, PixelMap& map, int level)
{
    if (!data || size < 18 || level <= 0)
        return false;
    const unsigned char* bytes = static_cast<const unsigned char*>(data);
    // The level packer writes plain 16-bit true-colour TGAs, with no image ID
    // or colour map, in the same row order as the page passed to LoadTexture.
    if (bytes[0] != 0 || bytes[1] != 0 || bytes[2] != 2 || bytes[16] != 16 ||
        bytes[17] != 0)
        return false;
    const int width = bytes[12] | (bytes[13] << 8);
    const int height = bytes[14] | (bytes[15] << 8);
    if (width <= 0 || height <= 0)
        return false;
    int expectedWidth = map.GetXSize(), expectedHeight = map.GetYSize();
    for (int i = 0; i < level; ++i) {
        if (expectedWidth == 1 && expectedHeight == 1)
            return false;
        expectedWidth = expectedWidth > 1 ? expectedWidth / 2 : 1;
        expectedHeight = expectedHeight > 1 ? expectedHeight / 2 : 1;
    }
    if (width != expectedWidth || height != expectedHeight)
        return false;
    const size_t pixels = static_cast<size_t>(width) * static_cast<size_t>(height);
    if (pixels > (size - 18) / 2)
        return false;
    // Read the 16-bit values as little-endian bytes. TGA's 18-byte header
    // does not guarantee native alignment, and no second 16-bit copy is needed.
    return map.UploadMipLevelLE(bytes + 18, level, width, height);
}

bool
RestoreTextureMips(_DiskFile& file, const TextureMipSource* levels, int count, PixelMap& map)
{
    if (!levels || count <= 0)
        return false;
    int64_t first = INT64_MAX, last = 0;
    for (int i = 0; i < count; ++i) {
        const TextureMipSource& level = levels[i];
        if (level.offset < 0 || level.size <= 0 || static_cast<int64_t>(level.offset) + level.size > INT32_MAX)
            return false;
        first = std::min<int64_t>(first, level.offset);
        last = std::max<int64_t>(last, static_cast<int64_t>(level.offset) + level.size);
    }
    // The cook writes a page's levels one after another, so the span is the
    // levels and their ASS headers.
    std::vector<unsigned char> span(static_cast<size_t>(last - first));
    if (!ReadAlignedFileRange(file, static_cast<int32>(first), span.data(), static_cast<int32>(span.size())))
        return false;
    for (int i = 0; i < count; ++i)
        if (!LoadTextureMip(span.data() + (levels[i].offset - first), static_cast<size_t>(levels[i].size), map, i + 1))
            return false;
    return true;
}

//=============================================================================
