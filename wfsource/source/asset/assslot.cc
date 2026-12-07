//=============================================================================
// assslot.cc: AssetSlot class, represents either the permanent assets, or a rooms worth
// Copyright ( c ) 1997,1998,1999,2000,2001,2002,2003 World Foundry Group  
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

// ===========================================================================
//	Abstract: AssetSlot class: manages the room assets
// Original Author: Kevin T. Seghetti
//=============================================================================

#include "assslot.hp"
#include "assets.hp"
#include <cpplib/libstrm.hp>
#include <iff/iffread.hp>
#include <gfx/texture.hp>
#include <game/loading_events.h>
#include <gfx/tga.hp>

//=============================================================================

AssetSlot::AssetSlot(int slotIndex, int roomIndex, binistream& roomStream, int maxAsset, void* memory, int memorySize, VideoMemory& videoMemory, PixelMapSource& pageSource, int32 streamFileOffset, const int32* originalOffsets, _DiskFile* mipDisk) :
	_slotIndex(slotIndex),
	_texturePixelMap(NULL),
	_assetsMemory(memory, memorySize MEMORY_NAMED( COMMA "Assets Memory " ) ),
    _videoMemory(videoMemory)
{
	MEMORY_NAMED(
		char szRoomName[ 32 ];
		sprintf( szRoomName, "Room #%d", roomIndex );
		_assetsMemory.Name( szRoomName );
	);

	DBSTREAM2 (casset << "AssetSlot::AssetSlot: slotIndex = " << slotIndex << std::endl; )
	assert(_slotIndex >=0);
	assert(_slotIndex < VideoMemory::MAX_SLOTS);

	// allocate large enough asset map
	_assetMap = new (_assetsMemory) AssetMap(maxAsset,_assetsMemory);
	assert(ValidPtr(_assetMap));

	assert(roomStream.good());
	const char* streamBase = (const char*)roomStream.GetMemoryPtr(0);	// at streamFileOffset in the level file

#if defined(DESIGNER_CHEATS)
	_videoMemory.ClearSlot(slotIndex);
#endif

	// loop through all strings, loading each asset into memory, and add it to the asset map
	DBSTREAM3( casset << "maxAsset = " << maxAsset << std::endl; )
	if (roomIndex == AssetManager::ROOM_PERM_INDEX && maxAsset > 0) wfloading::progress(0, maxAsset);
	bool compactBinaryAlpha = false;
	for(int assetIndex=0;assetIndex < maxAsset;++assetIndex)
	{
		DBSTREAM3 (casset << "assetIndex = " << assetIndex << std::endl; )
		assert(roomStream.good());
		IFFChunkIter chunkIter(roomStream);
		assert(chunkIter.GetChunkID().ID() == IFFTAG('A','S','S','\0'));

		// first read asset id
		int32 thisID;
		chunkIter.ReadBytes(&thisID,4);
		DBSTREAM3( casset << "thisID = " << (void*)thisID << std::endl; )
		packedAssetID id(thisID);
		DBSTREAM2( casset << "reading asset at id " << id << std::endl; )
#pragma message ("KTS: remove this extra copy, and just load the room data into the room slot, and calc pointers to it")
		int fileSize = chunkIter.BytesLeft();

		AssertMsg( id.Room() == roomIndex, "id.Room() = " << id.Room() << ", roomIndex = " << roomIndex );
		if(id.Type() == packedAssetID::RUV && id.Index() == 0xffe)
		{
			if (fileSize != 4 || memcmp(chunkIter.GetMemoryPtr(fileSize), "WF16", 4) != 0 || _texturePixelMap)
				FatalError("invalid texture format marker\n");
			compactBinaryAlpha = true;
			_assetMap->NULLAsset(assetIndex,id);
		}
		else if(id.Type() == packedAssetID::TGA)
		{
			switch(id.Index())
			{
				case 0xFFE:		// palette tga is always at index 0xffe
				{
					LoadTexture(chunkIter,_videoMemory.GetSlotPalettePixelMap(slotIndex));
					break;
				}
				case 0xFFF:			// texture tga is always at index 0xfff
				{
					// The page's own size picks its slot: the perm slot is created at
					// it, and a room's empty page means the cook put the room's
					// textures in the perm page, so the room samples the perm slot.
					const int size = chunkIter.BytesLeft();
					const char* tga = chunkIter.GetMemoryPtr(size);
					TGA_Header header;
					memcpy(&header, tga, sizeof(header));
					binistream textureStream((void*)tga, size);
					if(slotIndex == VideoMemory::PERMANENT_SLOT)
						LoadTexture(textureStream, *(_texturePixelMap = &_videoMemory.AllocatePermSlot(header.Width, header.Height, compactBinaryAlpha)));
					else if(header.Width == 0 || header.Height == 0)
						_texturePixelMap = &_videoMemory.GetSlotTexturePixelMap(VideoMemory::PERMANENT_SLOT);
					else
						LoadTexture(textureStream, *(_texturePixelMap = &_videoMemory.GetSlotTexturePixelMap(slotIndex)));
					if(header.Width && header.Height)	// a page with no CPU copy is read again from here
						_texturePixelMap->SetSource(&pageSource, originalOffsets ? originalOffsets[assetIndex] : streamFileOffset + int32(tga - streamBase), size);
					break;
				}
				default:
				{
                    // Standalone pages use TGA indices d00..eef: five page
                    // bits and four level bits. Level zero is the base image.
                    if (id.Index() >= 0xd00 && id.Index() < 0xef0) {
                        const int code = id.Index() - 0xd00;
                        StandaloneMipPage& standalone = _standalone[code / 16];
                        const int level = code % 16;
                        const char* data = chunkIter.GetMemoryPtr(fileSize);
                        int64_t offset = originalOffsets ? originalOffsets[assetIndex] : static_cast<int64_t>(streamFileOffset) + (data - streamBase);
                        int payloadSize = fileSize;
                        if (mipDisk && level > 0) {
                            if (fileSize != 8)
                                FatalError("invalid streamed mip descriptor\n");
                            const unsigned char* descriptor = reinterpret_cast<const unsigned char*>(data);
                            auto le32 = [](const unsigned char* p) -> uint32_t {
                                return uint32_t(p[0]) | (uint32_t(p[1]) << 8) | (uint32_t(p[2]) << 16) | (uint32_t(p[3]) << 24);
                            };
                            offset = le32(descriptor);
                            payloadSize = int(le32(descriptor + 4));
                        }
                        if (offset < 0 || offset > INT32_MAX || payloadSize < 18)
                            FatalError("invalid standalone mip texture asset\n");
                        if (level == 0) {
                            TGA_Header header;
                            memcpy(&header, data, sizeof(header));
                            const unsigned char* bytes = reinterpret_cast<const unsigned char*>(data);
                            if (standalone.map || bytes[0] != 0 || bytes[1] != 0 || bytes[2] != 2 ||
                                bytes[16] != 16 || bytes[17] != 0 || header.Width <= 0 || header.Height <= 0 ||
                                (VideoMemory::MaxTextureSize && (header.Width > VideoMemory::MaxTextureSize || header.Height > VideoMemory::MaxTextureSize)) ||
                                static_cast<int64_t>(header.Width) * header.Height * 2 + 18 != fileSize)
                                FatalError("invalid standalone mip texture dimensions\n");
#if defined(WF_TARGET_IOS) || defined(WF_TARGET_MACOS)
                            const bool keepPixels = true;
#else
                            const bool keepPixels = false;
#endif
                            standalone.map = new PixelMap(PixelMap::MEMORY_VIDEO, header.Width, header.Height, keepPixels, compactBinaryAlpha && code / 16 == 0);
                            standalone.map->Upload();
                            binistream stream((void*)data, fileSize);
                            LoadTexture(stream, *standalone.map);
                            standalone.map->SetSource(&pageSource, static_cast<int32>(offset), fileSize);
                            standalone.generation = RendererBackendGet().TextureGeneration();
                            standalone.revision = standalone.map->TextureRevision();
                        } else if (level <= 12 && standalone.map && level == standalone.count + 1 &&
                                   (mipDisk ? RestoreTextureMip(*mipDisk, static_cast<int32>(offset), payloadSize, *standalone.map, level, false) :
                                    LoadTextureMip(data, static_cast<size_t>(fileSize), *standalone.map, level))) {
                            standalone.levels[level - 1] = {static_cast<int32>(offset), payloadSize};
                            standalone.count = level;
                        } else {
                            std::cerr << "Could not upload standalone texture mip level " << level << std::endl;
                            if (standalone.map)
                                standalone.map->DisableMipLevels();
                        }
                        break;
                    }
                    // Texture-page mip levels follow the base TGA in order.
                    // The full 12-level range covers pages up to 4096 square.
                    const int level = 0xFFE - id.Index();
                    if (level >= 1 && level <= 12) {
                        const void* data = chunkIter.GetMemoryPtr(fileSize);
                        const int64_t offset = originalOffsets ? originalOffsets[assetIndex] :
                            static_cast<int64_t>(streamFileOffset) + (static_cast<const char*>(data) - streamBase);
                        if (offset >= 0 && offset <= INT32_MAX && fileSize > 0 &&
                            _texturePixelMap && level == _mipLevelCount + 1 &&
                            LoadTextureMip(data, static_cast<size_t>(fileSize),
                                           *_texturePixelMap, level)) {
                            _mipSources[level - 1] = {static_cast<int32>(offset), fileSize};
                            _mipLevelCount = level;
                        } else
                        {
                            std::cerr << "Could not upload texture mip level " << level << std::endl;
                            if (_texturePixelMap)
                                _texturePixelMap->DisableMipLevels();
                        }
                    } else {
                        AssertMsg(0,"id = " << id);
                    }
                    break;
				}
			}
			_assetMap->NULLAsset(assetIndex,id);
		}
		else
		{
			void* memory = new (_assetsMemory) char[fileSize];
			assert(ValidPtr(memory));

			chunkIter.ReadBytes((char*)memory,fileSize);
			assert(chunkIter.BytesLeft() == 0);

			// add to asset map
			assert(ValidPtr(_assetMap));
			_assetMap->SetAsset(assetIndex,id,memory,fileSize);
		}
		if (roomIndex == AssetManager::ROOM_PERM_INDEX) wfloading::progress(assetIndex + 1, maxAsset);
	}
	if (roomIndex == AssetManager::ROOM_PERM_INDEX) wfloading::progress(0, 0);
	DBSTREAM2( casset << "done reading assets" << std::endl; )
	_assetMap->Validate();
	DBSTREAM1( casset << *_assetMap << std::endl; )

   if(!_texturePixelMap)	// a room with no texture page asset samples its own slot, as before
      _texturePixelMap = &_videoMemory.GetSlotTexturePixelMap(_slotIndex);
   PixelMap& pm = *_texturePixelMap;
   _mipGeneration = RendererBackendGet().TextureGeneration();
   _mipTextureRevision = pm.TextureRevision();

// room ruv is always at index 4095
	packedAssetID rmuvID;
	rmuvID.Type( packedAssetID::RUV );
	rmuvID.Room( roomIndex );
	rmuvID.Index( 4095 );			    // maximum
	binistream rmuvstream = LookupAsset( rmuvID );
	_rmuv = RMUV(LoadChunk(rmuvstream, IFFTAG('r','m','u','v')),pm.GetXPositionInVideoMemory(),pm.GetYPositionInVideoMemory());

// room cyc is always at index 4095
	packedAssetID ccycID;
	ccycID.Type( packedAssetID::CYC );
	ccycID.Room( roomIndex );
	ccycID.Index( 4095 );
	binistream ccycstream = LookupAsset( ccycID );
	_ccyc = CCYC( LoadChunk(ccycstream, IFFTAG('c','c','y','c')), pm.GetXPositionInVideoMemory(), pm.GetYPositionInVideoMemory() );

	Validate();
}

void
AssetSlot::RestoreMipLevels(_DiskFile& file)
{
    const unsigned generation = RendererBackendGet().TextureGeneration();
    for (StandaloneMipPage& standalone : _standalone) {
        if (!standalone.map || !standalone.count || !generation || standalone.generation == generation)
            continue;
        standalone.map->GetTextureHandle();
        standalone.generation = generation;
        if (!standalone.map->MipSourceValid() || standalone.map->TextureRevision() != standalone.revision)
            continue;
        for (int i = 0; i < standalone.count; ++i) {
            const MipSource& source = standalone.levels[i];
            if (!RestoreTextureMip(file, source.offset, source.size, *standalone.map, i + 1)) {
                std::cerr << "Could not restore standalone texture mip level " << i + 1 << std::endl;
                standalone.map->DisableMipLevels();
                break;
            }
        }
    }
    if (!_mipLevelCount || !generation || generation == _mipGeneration)
        return;
    PixelMap& page = *_texturePixelMap;
    // Recreate the base first, outside renderer batch submission. A mutable
    // atlas must never restore the pre-update mip data from disk.
    page.GetTextureHandle();
    _mipGeneration = generation;
    if (!page.MipSourceValid() || page.TextureRevision() != _mipTextureRevision)
        return;
    for (int i = 0; i < _mipLevelCount; ++i) {
        const MipSource& source = _mipSources[i];
        if (!RestoreTextureMip(file, source.offset, source.size, page, i + 1)) {
            std::cerr << "Could not restore texture mip level " << i + 1 << std::endl;
            page.DisableMipLevels();
            break;
        }
    }
}

//=============================================================================

AssetSlot::~AssetSlot()
{
	Validate();
    for (StandaloneMipPage& page : _standalone)
        delete page.map;
#pragma message ("KTS: how do I control the order of destruction? (I need to make sure the RMUV has been destroyed by the time the next line runs")
//	DELETE_CLASS (_rmuvMemory);		    // goes away automaticaly when slot is destructed
}

const PixelMap*
AssetSlot::GetMipPage(unsigned index) const
{
    return index >= 1 && index <= 31 ? _standalone[index - 1].map : NULL;
}

//=============================================================================

#if SW_DBSTREAM
std::ostream&
AssetSlot::_print( std::ostream& s ) const
{
	s << _assetsMemory << std::endl;

	return s;
}
#endif


//=============================================================================

void*
AssetSlot::LoadChunk( binistream& stream,  int32 tag)
{
	Validate();
	int32 chunkName;
	stream >> chunkName;
	AssertMsg( chunkName == tag, "chunkName = " << ChunkID( chunkName ) );
	int32 size;
	stream >> size;
	assert(size >= 0);
	assert(size < 10000);			    // some limit
	//std::cout << "size = " << size << std::endl;

//	char* _rmuvMemory = (char*)_assetsMemory.Allocate(sizeof(char)*(size+8));
	char* data = new (_assetsMemory) char[ size+8 ];
	assert( ValidPtr( data ) );
	*((int32*)data) = chunkName;
	*((int32*)(data+4)) = size;
	stream.read(data+8,size);
   return data;
}

//=============================================================================
