"""Choose the reviewed source texture for each Cloudgate Gompa surface.

Unlisted faces retain the original colour atlas.  The mapping is deliberately
based on both the model and the material key: the same colour key is used for
unrelated objects throughout the village.
"""

# Explicit source dependencies for the incremental clock builder. These are
# read dynamically by key during export, so static path discovery needs names.
SOURCE_FILES = (
    'textures/src/granite-cliff.png', 'textures/src/granite-dark.png',
    'textures/src/boulder.png', 'textures/src/rhododendron.png', 'textures/src/juniper.png',
    'textures/src/drystone.png', 'textures/src/earth-grass.png', 'textures/src/snow-rock.png',
    'textures/src/clock-face.png', 'textures/src/hall-whitewash.png', 'textures/src/red-frieze.png',
    'textures/src/flagstones.png', 'textures/src/gold-leaf.png', 'textures/src/drum-wrap.png',
    'textures/src/chorten-render.png', 'textures/src/brocade.png', 'textures/src/house-wall.png',
    'textures/src/window.png', 'textures/src/roof-edge.png', 'textures/src/roof-top.png',
    'textures/src/stair-tread.png', 'textures/src/parapet-stone.png',
    'textures/src/rubble-step.png', 'textures/src/timber.png', 'textures/src/chimney-smoke.png',
)


def texture_for(model: str, color: str, normal_z: float = 0.0) -> str | None:
    if model.startswith('Smoke') and color == 'cloud':
        return 'chimney-smoke'
    if model == 'Rock':
        return {'rock': 'granite-cliff', 'rockdark': 'granite-dark',
                'court': 'flagstones', 'stone': 'drystone'}.get(color)
    if model == 'Snowcaps' and color == 'snow':
        return 'snow-rock'
    if model in ('Terraces', 'TerracesOptimized', 'TerraceSides', 'TerraceSidesSmall'):
        return {'earth': 'earth-grass', 'stone': 'drystone', 'wallshade': 'drystone'}.get(color)
    if model == 'Walls' and color == 'stone':
        return 'drystone'
    if model == 'Boulders':
        return {'rockdark': 'boulder', 'green': 'juniper', 'foliage-red': 'rhododendron'}.get(color)
    if model == 'StairSlope':
        return {'rock': 'granite-cliff', 'rockdark': 'granite-dark'}.get(color)
    if model == 'Stair':
        return {'stone': 'stair-tread', 'wallshade': 'drystone', 'white': 'parapet-stone', 'rubble-step': 'rubble-step'}.get(color)
    if model.startswith(('house_', 'HouseBlock')):
        if color == 'roofred':
            return 'roof-top' if abs(normal_z) > .7 else 'roof-edge'
        return {'white': 'house-wall', 'darkred': 'red-frieze',
                'dark': 'window', 'wood': 'timber', 'darkwood': 'timber'}.get(color)
    if model == 'Monastery':
        return {'white': 'hall-whitewash', 'darkred': 'red-frieze',
                'gold': 'gold-leaf', 'darkwood': 'timber'}.get(color)
    if model == 'Chorten' and color == 'white':
        return 'chorten-render'
    if model in ('Dial', 'DialLit') and color == 'cream':
        return 'clock-face'
    if model in ('Bridge', 'Stable', 'WaterWheel', 'WheelTrestle', 'WaterFlume', 'MillWheel'):
        return {'wood': 'timber', 'darkwood': 'timber'}.get(color)
    if model.startswith(('PrayerWheel', 'WheelTurn', 'WheelPart')) and color in ('red', 'darkred'):
        return 'drum-wrap'
    if model.startswith(('Dancer', 'Drummer', 'Cymbalist')) and color == 'robe':
        return 'brocade'
    return None
