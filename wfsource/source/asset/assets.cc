//=============================================================================
// Assets.cc: AssetManager class
// Copyright ( c ) 1997,1999,2000,2001,2002,2003 World Foundry Group  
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
//	Abstract: AssetManager class: manages the room assets
// Original Author: Kevin T. Seghetti
//=============================================================================

#include <cpplib/libstrm.hp>
#include "assets.hp"
#include "assslot.hp"
#include <asset/mipstream.hp>
#include <gfx/texture.hp>
#include <gfx/static_mesh.hp>

//=============================================================================

AssetManager::AssetManager( size_t cbPermMemory, size_t cbRoomMemory, int numActiveRoomSlots, int roomPageWidth, int roomPageHeight, VideoMemory& videoMemory, _DiskFile& diskFile, Memory& memory, AssetCallback& callback ) :
    _videoMemory(videoMemory),
   _diskFile(diskFile),
   _memory(memory),
   _callback(callback)
{
	_cbPermMemory = cbPermMemory;
	_cbRoomMemory = cbRoomMemory;
	_numActiveRoomSlots = numActiveRoomSlots;
	assert( _numActiveRoomSlots >= 1 && _numActiveRoomSlots <= MAX_ACTIVE_ROOMS );

	// Layout: [perm][room0][room1]…[room(N-1)], N = _numActiveRoomSlots. PERM is at
	// a CONSTANT offset 0 — decoupled from the room-slot count — and the room slots
	// stream in after it. (PERM keeps array index PERM_SLOT_INDEX; only its memory
	// offset moved to the front.) A single-room level pays cbPerm + 1×cbRoom, not ×9.
	_assetMemory = new ( HALLmalloc ) char [ _cbPermMemory + _numActiveRoomSlots * _cbRoomMemory ];
	assert( ValidPtr( _assetMemory ) );

	for ( int idxRoomSlot=0; idxRoomSlot < MAX_ACTIVE_SLOTS; ++idxRoomSlot )
		_assets[idxRoomSlot] = NULL;

	_assetStringMapEntries = 0;

	// The level's room texture slots, before its first frame; freed in ~AssetManager.
	_videoMemory.AllocateRoomSlots(_numActiveRoomSlots, roomPageWidth, roomPageHeight);
}

//=============================================================================

AssetManager::~AssetManager()
{
	// Free the asset slots first (per-level pool — order-independent).
	for(int index=0;index < MAX_ACTIVE_SLOTS;++index)
	{
		if(_assets[index])
			MEMORY_DELETE(_memory,_assets[index],AssetSlot);
	}
	_videoMemory.FreeLevelSlots();		// level shutdown: the only place texture slots go
	// _levelTOC._toc (HAL) and _assetMemory (HAL) are both members of this
	// class; LIFO requires the most-recent first. _levelTOC._toc is loaded
	// during LoadLevelData (well after the ctor allocated _assetMemory), so
	// _toc sits ABOVE _assetMemory on the HAL stack — Free _toc first via
	// the explicit Clear() (so the implicit ~DiskTOC after this body is a
	// no-op), then Free _assetMemory. Both were historically leaked because
	// UnloadLevel never ran cleanly to completion; the missing Frees would
	// leave large blocks on top of HALLmalloc that the rest of ~Level can't
	// get past.
	_levelTOC.Clear();
	HALLmalloc.Free(_assetMemory);
}

//==============================================================================

void 
AssetManager::Validate() const
{
   assert(ValidPtr(_assets));
   assert(ValidPtr(_assetMemory));
   _videoMemory.Validate();
   _diskFile.Validate();
    _memory.Validate();
}

//=============================================================================

#if SW_DBSTREAM
std::ostream&
AssetManager::_print( std::ostream& s ) const
{
	s << "Asset manager" << std::endl;

	s << "Perm" << std::endl;
	assert( _assets[ PERM_SLOT_INDEX ] );
	s << *_assets[ PERM_SLOT_INDEX ] << std::endl;

	for ( int idxRoom=0; idxRoom<PERM_SLOT_INDEX; ++idxRoom )
	{
		s << "Room " << idxRoom << std::endl;
		if ( _assets[ idxRoom ] )
			s << *_assets[ idxRoom ];
	}

	return s;
}
#endif

//=============================================================================

struct CHUNKHDR
{
	int32 tag;
	int32 size;
};

//=============================================================================

void
AssetManager::LoadPermanents()
{
	DBSTREAM1( casset << "AssetManager::LoadPermanents:" << std::endl; )
	assert(_assets[PERM_SLOT_INDEX] == NULL);

	_levelTOC.Validate();
	_diskFile.Validate();

//	_diskFile.SeekForward(_toc[TOC_PERM_INDEX]._offsetInDiskFile);  // permanent offset index = 0
	_diskFile.SeekForward(_levelTOC.GetTOCEntry(TOC_PERM_INDEX)._offsetInDiskFile);  // permanent offset index = 0
	DBSTREAM3( casset << "roomoffset = " << _levelTOC.GetTOCEntry(TOC_PERM_INDEX)._offsetInDiskFile << std::endl; )
//	AssertMsg(_levelTOC.GetTOCEntry(TOC_PERM_INDEX)._size <  STREAM_BUFFER_SIZE,"_levelTOC.GetTOCEntry(TOC_PERM_INDEX)._size = " << _levelTOC.GetTOCEntry(TOC_PERM_INDEX)._size << ", STREAM_BUFFER_SIZE =" << STREAM_BUFFER_SIZE);  // otherwise it won't fit
	assert(_levelTOC.GetTOCEntry(TOC_PERM_INDEX)._size % DiskFileCD::_SECTOR_SIZE == 0);

	const DiskTOC::TOCEntry& entry = _levelTOC.GetTOCEntry(TOC_PERM_INDEX);
    CompactMipAssets compact;
    if (!ReadCompactMipAssets(_diskFile, entry._offsetInDiskFile, entry._size, compact) || compact.bytes.empty())
        FatalError("invalid permanent asset chunk\n");
    const int maxAsset = static_cast<int>(compact.offsets.size());
    binistream roomStream(compact.bytes.data(), static_cast<int32>(compact.bytes.size()));

	// PERM memory is at offset 0 (constant, independent of the room-slot count).
	_assets[PERM_SLOT_INDEX] = new (_memory) AssetSlot(PERM_SLOT_INDEX, AssetManager::ROOM_PERM_INDEX,roomStream, maxAsset, (void*)&_assetMemory[0],_cbPermMemory,_videoMemory,
		*this, entry._offsetInDiskFile + int32(sizeof(CHUNKHDR)), compact.offsets.data(), compact.hasMipLevels ? &_diskFile : NULL);
	assert(ValidPtr(_assets[PERM_SLOT_INDEX]));
    _diskFile.SeekRandom(entry._offsetInDiskFile + entry._size);
}

//=============================================================================

void
AssetManager::LoadRoomSlot(int roomIndex, int slotNum)
{
	DBSTREAM2( casset << "AssetManager::LoadRoom: loading room #" << roomIndex << " into slot #" << slotNum << std::endl; )
	assert(roomIndex >= 0);

   //kts this will get caught by GetTOCEntry, below
	//AssertMsg(roomIndex < _maxRooms,"roomIndex = " << roomIndex << ", number of rooms = " << _maxRooms);
	assert(slotNum >= 0);
	assert(slotNum < MAX_ACTIVE_SLOTS);
	// Fail fast if the level needs more active room slots than its 'SLOT' declared
	// (else the room would write past the allocated asset buffer). Raise 'SLOT'.
	AssertMsg(slotNum < _numActiveRoomSlots,
	          "room slot " << slotNum << " >= declared 'SLOT' count " << _numActiveRoomSlots
	          << " — raise 'SLOT' in the level's RAM chunk");
	assert(_assets[slotNum] == NULL);

	_levelTOC.Validate();

	const DiskTOC::TOCEntry& entry = _levelTOC.GetTOCEntry(roomIndex+TOC_FIRST_ROOM_INDEX);
//	std::cout << "Toc = " << _levelTOC << std::endl;
//	std::cout << "roomIndex = " << roomIndex << std::endl;
//	std::cout << "loadRoomSlot seeking to : " << entry._offsetInDiskFile << std::endl;  // permanent offset index = 0
	_diskFile.SeekRandom(entry._offsetInDiskFile);  // permanent offset index = 0
	DBSTREAM3( casset << "roomoffset = " << entry._offsetInDiskFile << std::endl; )
	assert(entry._size % DiskFileCD::_SECTOR_SIZE == 0	);
	//char* streamBuffer = new (HALScratchLmalloc) char[entry._size];
	char* streamBuffer = new (HALLmalloc) char[entry._size];
	_diskFile.ReadBytes(streamBuffer,entry._size);
 	CHUNKHDR& chdr = *((CHUNKHDR*)streamBuffer);
#if DO_ASSERTIONS
	int roundedSize = chdr.size + (DiskFileCD::_SECTOR_SIZE-(chdr.size%DiskFileCD::_SECTOR_SIZE));  // round up to next sector size
#endif
	AssertMsg(roundedSize == entry._size, chdr.size << "," << entry._size << "," << roundedSize << ",toc = " << _levelTOC);

	int maxAsset = 0;
	{
		binistream roomStream((void*)(((char*)streamBuffer)+sizeof(CHUNKHDR)),chdr.size);
		roomStream.seekg(0);
		while(roomStream.getFilelen() > roomStream.tellg())
		{
			assert(roomStream.good());
			IFFChunkIter roomChunkIter(roomStream);
			++maxAsset;
			assert(maxAsset < 4000);	// arbitrary; bumped 1000→4000 for qbert 1344-actor pyramid (2026-05-09)
		}
	}
	binistream roomStream((void*)(((char*)streamBuffer)+sizeof(CHUNKHDR)),chdr.size);

	// Room slots stream in AFTER the perm block: offset cbPerm + slotNum × cbRoom.
	_assets[slotNum] = new (_memory) AssetSlot(slotNum, roomIndex,roomStream, maxAsset, (void*)&_assetMemory[_cbPermMemory + _cbRoomMemory*slotNum],_cbRoomMemory,_videoMemory,
		*this, entry._offsetInDiskFile + int32(sizeof(CHUNKHDR)));
	assert(ValidPtr(_assets[slotNum]));
	HALLmalloc.Free(streamBuffer);
	StaticMeshAtlasChanged();	// this room's textures now occupy the slot's VRAM: baked UVs may be stale
}

//==============================================================================

void
AssetManager::ReloadPixelMap(PixelMap& map, int32 offset, int32 size)
{
	// Whole sectors, as LoadRoomSlot reads; heap, as it runs mid-frame. Starting
	// 4 bytes early keeps LoadTexture's 2-byte alignment shift in the buffer.
	const int32 sector = DiskFileCD::_SECTOR_SIZE;
	const int32 start = (offset - 4) / sector * sector;
	const int32 span = (offset + size - start + sector - 1) / sector * sector;
	char* buffer = new char[span];
	_diskFile.SeekRandom(start);
	_diskFile.ReadBytes(buffer, span);
	binistream page(buffer + (offset - start), size);
	LoadTexture(page, map);
	delete [] buffer;
}

//==============================================================================

void
AssetManager::RestoreMipLevels()
{
    for (int slot = 0; slot < MAX_ACTIVE_SLOTS; ++slot)
        if (_assets[slot]) _assets[slot]->RestoreMipLevels(_diskFile);
}

//==============================================================================

void
AssetManager::FreeRoomSlot(int slotNum)
{
	DBSTREAM2( casset << "FreeRoom: " << slotNum << std::endl; )
	assert(slotNum >= 0);
	assert(slotNum < MAX_ACTIVE_SLOTS);
	assert(ValidPtr(_assets[slotNum]));

  	MEMORY_DELETE(_memory,_assets[slotNum],AssetSlot);
	_assets[slotNum] = NULL;
	StaticMeshAtlasChanged();	// the slot's VRAM is free for another room's textures
}

//==============================================================================

void
AssetManager::ReadAssetMap(binistream& mapStream)
{
	const int MAX_ASMP_SIZE = DiskFileCD::_SECTOR_SIZE * 64;  // bumped 16→64 for qbert 1344-actor pyramid (2026-05-09; 16-round palettes)

	IFFChunkIter mapChunkIter(mapStream);
	assert(mapChunkIter.GetChunkID().ID() == IFFTAG('A','S','M','P'));
	assert(mapChunkIter.BytesLeft() <=  MAX_ASMP_SIZE);  // didn't pre-allocate a large enough buffer, increase MAX_ASMP_SIZE above

	while(mapChunkIter.BytesLeft())
	{
		mapChunkIter.ReadBytes(&_assetStringMap[_assetStringMapEntries]._id,4);
		IFFChunkIter* stringIter = mapChunkIter.GetChunkIter(HALScratchLmalloc);
		assert(stringIter->GetChunkID().ID() == IFFTAG('S','T','R','\0'));
		assert(stringIter->BytesLeft() < 32);
		stringIter->ReadBytes(&_assetStringMap[_assetStringMapEntries]._name,stringIter->BytesLeft());
		MEMORY_DELETE(HALScratchLmalloc,stringIter,IFFChunkIter);
		++_assetStringMapEntries;
		assert(_assetStringMapEntries <= 1024);   // bumped to 4000 on 2026-05-10 for qbert fan-out, reverted 2026-05-10 after Phase 1 (pair with assets.hp:116)
	}

}

//==============================================================================

binistream
AssetManager::GetAssetStream(packedAssetID asset) const  // return a binistream which will iterate the given asset
{
	DBSTREAM2( casset << "GetAssetStream: " << asset << std::endl; )
	// first figure out which list to look in
	int slotIndex = _callback.GetSlotIndex(asset.Room());
	DBSTREAM2( casset << "slotIndex =" << slotIndex << std::endl; )
	assert(slotIndex >= 0);
	assert(slotIndex < MAX_ACTIVE_SLOTS);

	return _assets[slotIndex]->LookupAsset(asset);
}

//=============================================================================

const void*
AssetManager::LookupAssetMemory(packedAssetID id)
{
   int slotIndex = _callback.GetSlotIndex(id.Room());
   return GetAssetSlot(slotIndex).LookupAssetMemory(id);
}

//=============================================================================

LookupTextureStruct
AssetManager::LookupTexture(const char* name, int32 userData)			// in streaming, this should be an asset ID
{
	DBSTREAM2( casset << "LookupTexture: " << std::endl; )

	assert(strlen(name));
	packedAssetID assetID(userData);
	DBSTREAM2( casset << "packedassetID = " << assetID << std::endl; )

	int slotIndex = _callback.GetSlotIndex(assetID.Room());
	AssetSlot& slot = GetAssetSlot(slotIndex);
	_RMUV* rmuv = slot.GetRMUV().GetRMUV(name);

	AssertMsg(ValidPtr(rmuv),"could not find texture <" << name <<"> in room " << assetID.Room());
	DBSTREAM2( casset << "returning " << *rmuv << std::endl; )
    if (rmuv->mipPage) {
        const PixelMap* page = slot.GetMipPage(rmuv->mipPage);
        if (!page && &slot.GetTexturePixelMap() == &GetAssetSlot(PERM_SLOT_INDEX).GetTexturePixelMap())
            page = GetAssetSlot(PERM_SLOT_INDEX).GetMipPage(rmuv->mipPage);
        if (!page)
            FatalError("missing standalone mip texture page\n");
        return LookupTextureStruct(*((Texture*)rmuv), *page);
    }
    return LookupTextureStruct(*((Texture*)rmuv),slot.GetTexturePixelMap());
}                 

//==============================================================================
