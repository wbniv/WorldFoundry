//============================================================================
// vmem.cc: video memory map managment
// Copyright (c) 1997,1998,1999,2000,2001 World Foundry Group.  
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
#include "vmem.hp"
#include "display.hp"

//=============================================================================
// Runtime-overridable VRAM slot sizes — defaults match the legacy compile-
// time enums (256² everywhere). main.cc sets these from CLI flags before
// VideoMemory is constructed. See
// docs/plans/2026-05-30-runtime-vram-cli-overrides.md.
#if !defined(VIDEO_MEMORY_IN_ONE_PIXELMAP)
int VideoMemory::VRAMPaletteWidth    = 256;
int VideoMemory::VRAMPaletteHeight   = 8;
// Page-size ceilings: allocate only the level's actual page dimensions.
// 8192 is cast1's largest tested power-of-two edge; the device limit is
// checked separately. The level's texture memory budget determines its art size.
int VideoMemory::VRAMPermanentWidth  = 8192;
int VideoMemory::VRAMPermanentHeight = 8192;
int VideoMemory::VRAMTransientWidth  = 256;
int VideoMemory::VRAMTransientHeight = 256;
#endif
int VideoMemory::MaxTextureSize = 0;

//=============================================================================

VideoMemory::VideoMemory(Display& display)
{
	for(int index=0;index < MAX_SLOTS;++index)
	{
		_textures[index] = NULL;
		_palettes[index] = NULL;
	}
	AllocateTextureSlots(display);
#if !defined(WF_TARGET_IOS) && !defined(WF_TARGET_MACOS)
	// The device's page-edge limit, checked when a level's slots are created.
	GLint maxTexture = 0, maxRenderbuffer = 0;
	glGetIntegerv(GL_MAX_TEXTURE_SIZE, &maxTexture);
	glGetIntegerv(GL_MAX_RENDERBUFFER_SIZE, &maxRenderbuffer);
	MaxTextureSize = maxTexture;
	std::printf("VideoMemory: GL_MAX_TEXTURE_SIZE %d GL_MAX_RENDERBUFFER_SIZE %d\n", int(maxTexture), int(maxRenderbuffer));
#endif
	Validate();
}

//=============================================================================

VideoMemory::~VideoMemory()
{
	Validate();
	FreeLevelSlots();
	for(int index=MAX_TRANSIENT_SLOTS-1;index >= 0;--index)
		MEMORY_DELETE(HALLmalloc,_palettes[index],PixelMap);
	MEMORY_DELETE(HALLmalloc,_palettes[PERMANENT_SLOT],PixelMap);
}


static PixelMap*
LevelSlot(const char* page, int width, int height, int limitWidth, int limitHeight, bool compactBinaryAlpha = false)
{
	const int deviceLimit = VideoMemory::MaxTextureSize;
	if(width > limitWidth || height > limitHeight || (deviceLimit && (width > deviceLimit || height > deviceLimit)))
	{
		char error[256];
		snprintf(error, sizeof(error), "VideoMemory: the level's %s page is %dx%d, over its %dx%d limit "
			"(--vram-%s-width/height) or GL_MAX_TEXTURE_SIZE %d\n", page, width, height,
			limitWidth, limitHeight, page[0] == 'p' ? "perm" : "slot", deviceLimit);
		FatalError(error);
	}
	// Heap, not HALLmalloc: the slot outlives the LIFO allocations made while
	// the level loads. Its texture is created now, never during play. No CPU
	// copy (pages are re-read after a context loss), but Metal needs pixels.
#if defined(WF_TARGET_IOS) || defined(WF_TARGET_MACOS)
	const bool keepPixels = true;
#else
	const bool keepPixels = false;
#endif
	PixelMap* slot = new PixelMap(PixelMap::MEMORY_VIDEO, width > 0 ? width : 1, height > 0 ? height : 1, keepPixels, compactBinaryAlpha);
	slot->Upload();
	return slot;
}


void
VideoMemory::AllocateRoomSlots(int count, int width, int height)
{
	assert(count >= 0 && count <= MAX_TRANSIENT_SLOTS);
	for(int index=0;index < count && width > 0 && height > 0;++index)
	{
		assert(_textures[index] == NULL);
		_textures[index] = LevelSlot("room", width, height, VRAMTransientWidth, VRAMTransientHeight);
	}
}


PixelMap&
VideoMemory::AllocatePermSlot(int width, int height, bool compactBinaryAlpha)
{
	assert(_textures[PERMANENT_SLOT] == NULL);
	_textures[PERMANENT_SLOT] = LevelSlot("perm", width, height, VRAMPermanentWidth, VRAMPermanentHeight, compactBinaryAlpha);
	return *_textures[PERMANENT_SLOT];
}


void
VideoMemory::FreeLevelSlots()
{
	for(int index=0;index < MAX_SLOTS;++index)
	{
		delete _textures[index];
		_textures[index] = NULL;
	}
}

//=============================================================================

PixelMap*
VideoMemory::AllocateTextureSlot
(
	Display& /*display*/,
	const int16 basex, const int16 basey,
	const uint16 width, const uint16 height
)
{
#if defined(VIDEO_MEMORY_IN_ONE_PIXELMAP)   
    PixelMap& videoMemory = display.GetVideoMemoryPixelMap();
	videoMemory.Validate();

	// is the rectangle in VRAM?
	assert( basex >= 0 && basex < Display::VRAMWidth );
	assert( basey >= 0 && basey < Display::VRAMHeight );
	assert( basex + width >= 0 && basex + width <= Display::VRAMWidth );
	assert( basey + height >= 0 && basey + height <= Display::VRAMHeight );

	PixelMap * slot = new (HALLmalloc) PixelMap( videoMemory, basex, basey, width, height );
#else
	PixelMap * slot = new (HALLmalloc) PixelMap( PixelMap::MEMORY_VIDEO, width, height );
#endif
	ValidatePtr( slot );
	return slot;
}

//=============================================================================

#if defined(DESIGNER_CHEATS)
static Color slotColors[VideoMemory::MAX_SLOTS] =
{
	Color(64,0,0),
	Color(0,64,0),
	Color(0,0,64),
	Color(32,32,32)
};

//-----------------------------------------------------------------------------

void
VideoMemory::ClearSlot(int slotIndex) const		// set slot back to background color, for debugging
{
	assert(slotIndex >= 0);
	assert(slotIndex < MAX_SLOTS);
	if(_textures[slotIndex])	// texture slots exist only while a level is loaded
		_textures[slotIndex]->Clear(slotColors[slotIndex]);
	AssertMsg(ValidPtr(_palettes[slotIndex]),"slotIndex = " << slotIndex);
	_palettes[slotIndex]->Clear(slotColors[slotIndex]);
}

#endif
//=============================================================================

void
VideoMemory::AllocateTextureSlots(Display& display)
{
	// allocate the master palette area
	_palettes[PERMANENT_SLOT] = AllocateTextureSlot
	(
		display,
		VRAMPaletteBaseX,
		VRAMPaletteBaseY,
		VRAMPaletteWidth,
		VRAMPaletteHeight
	 );
	assert( ValidPtr( _palettes[PERMANENT_SLOT] ) );
	// The texture slots are the level's (AllocateRoomSlots, AllocatePermSlot).

	// Legacy VIDEO_MEMORY_IN_ONE_PIXELMAP packs all slots into one VRAM rect, so
	// it assumed exactly 3 transient slots. The modern GL path gives each slot its
	// own texture (AllocateTextureSlot below), so any count works — the chunk-
	// streaming grid raises this to 9. Keep the hard ==3 guard only for the legacy
	// packed-VRAM build.
#if defined(VIDEO_MEMORY_IN_ONE_PIXELMAP)
	assert( MAX_TRANSIENT_SLOTS == 3 );
#endif

	// allocate the transient palette slots
	for( int transientIndex = 0; transientIndex < MAX_TRANSIENT_SLOTS; ++transientIndex)
	{
		_palettes[transientIndex] = AllocateTextureSlot
		(
		    display,
#if defined(VIDEO_MEMORY_IN_ONE_PIXELMAP)
			VRAMPaletteBaseX,
			uint16( VRAMPaletteBaseY + ( ( (int16)transientIndex + 1 ) * VRAMPaletteHeight ) ),
#else
            0,0,
#endif
			VRAMPaletteWidth,
			VRAMPaletteHeight
		 );
		assert( ValidPtr( _palettes[transientIndex] ) );
	}

#if defined(DESIGNER_CHEATS)
    // so that designer can tell by looking at video memory which slots have been loaded
	for(int slotIndex=0;slotIndex<MAX_SLOTS;++slotIndex)
		ClearSlot(slotIndex);
#endif
}

//=============================================================================
