//=============================================================================
// DiskFileHD.cc:
// Copyright ( c ) 1996,97,99,2026 World Foundry Group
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
// Description: DiskFileHD — reads bundled game assets (cd.iff) through the
// platform-agnostic AssetAccessor interface. POSIX fd / AAssetManager /
// future backends all look the same from here.
// Original Author: Kevin T. Seghetti
//============================================================================

#include <pigsys/pigsys.hp>
#include <hal/diskfile.hp>
#include <hal/asset_accessor.hp>
#include <cstdio>

//=============================================================================

void
HalInitFileSubsystem()
{
}

//=============================================================================

void
DiskFileHD::Validate() const
{
	_DiskFile::Validate();
	assert(_fileHandle);
}

//=============================================================================


DiskFileHD::DiskFileHD( const char* fileName ) : _DiskFile( fileName )
{
	_currentFilePosition = 0;

	AssetAccessor& fs = HALGetAssetAccessor();
	_fileHandle = fs.OpenForRead(fileName);
	AssertMsg( _fileHandle, "filename = " << fileName );
	if ( _fileHandle )
	{
#if DO_ASSERTIONS
		_fileSize = static_cast<int32>(fs.Size(_fileHandle));
#endif
		int64_t seekok = fs.SeekAbsolute(_fileHandle, 0);
		AssertMsg( seekok != -1, "Error during seek" );

		assert(_fileSize > 0);
		_cbFileOffset = 0;
	}
}

//=============================================================================

DiskFileHD::~DiskFileHD()
{
	Validate();
	HALGetAssetAccessor().Close(_fileHandle);
}

//=============================================================================

void
DiskFileHD::SeekRandom( int32 position )
{
	Validate();
	if ( position < 0 || position % DiskFileCD::_SECTOR_SIZE )
	{
		char message[ 96 ];
		snprintf( message, sizeof message, "DiskFileHD: seek to %ld, not a sector boundary\n", long( position ) );
		FatalError( message );
	}
	AssertMsg( position <= _fileSize, "position = " << position << ", _fileSize = " << _fileSize );

	// The accessor's handle stands at _currentFilePosition after every seek and
	// every whole read, so a seek to it moves nothing: make no accessor call.
	if ( position == _currentFilePosition )
		return;
	const int64_t target = static_cast<int64_t>( _cbFileOffset ) + position;
	if ( HALGetAssetAccessor().SeekAbsolute( _fileHandle, target ) != target )
	{
		char message[ 96 ];
		snprintf( message, sizeof message, "DiskFileHD: seek to %ld failed\n", long( position ) );
		FatalError( message );
	}
	_currentFilePosition = position;
}

//=============================================================================

// Reads continue from the current position. Before 2026-12-12 every read needed
// a SeekRandom first, even to the position the last read ended at: the rule came
// with the PlayStation CD file (DiskFileCD, removed in 89446db5f), whose authors
// were unsure whether a CD read continues where the last one stopped. A seek is
// now needed only to move, sizes and positions stay whole sectors, and a short
// read stops the game in every build.
void
DiskFileHD::ReadBytes( void* buffer, int32 size )
{
	Validate();
	if ( !buffer || size <= 0 || size % DiskFileCD::_SECTOR_SIZE || _currentFilePosition % DiskFileCD::_SECTOR_SIZE )
	{
		char message[ 128 ];
		snprintf( message, sizeof message, "DiskFileHD: read of %ld bytes at %ld, not whole sectors\n",
		          long( size ), long( _currentFilePosition ) );
		FatalError( message );
	}
	AssertMsg( (_fileSize - _currentFilePosition) >= size, "_fileSize=" << _fileSize << ", _currentFilePosition=" << _currentFilePosition << ", size=" << size );

	const int64_t cbRead = HALGetAssetAccessor().Read( _fileHandle, buffer, size );
	if ( cbRead != size )
	{
		char message[ 128 ];
		snprintf( message, sizeof message, "DiskFileHD: read of %ld bytes at %ld returned %lld (past the end, or an I/O error)\n",
		          long( size ), long( _currentFilePosition ), static_cast<long long>( cbRead ) );
		FatalError( message );
	}
	_currentFilePosition += size;
}

//=============================================================================
