// Build independent mip levels for selected opaque textures in an atlas.
// The reserved border repeats the opposite edge of each texture.
use std::path::Path;

use crate::bitmap::Bitmap;
use crate::config::Config;

pub const LEVELS: i32 = 3;
pub const PADDING: i32 = 1 << LEVELS;

pub fn selected(bitmap: &Bitmap, cfg: &Config) -> bool {
    let name = Path::new(&bitmap.name).file_name()
        .and_then(|name| name.to_str()).unwrap_or("").to_ascii_lowercase();
    cfg.mip_mapping && cfg.mip_textures.iter().any(|candidate| *candidate == name)
}

// Page zero is the ordinary atlas; selected images share packed mip page 1.
pub fn page_index(bitmap: &Bitmap, cfg: &Config) -> Option<usize> {
    let name = Path::new(&bitmap.name).file_name()
        .and_then(|name| name.to_str()).unwrap_or("").to_ascii_lowercase();
    if selected(bitmap, cfg) { return Some(1); }
    cfg.separate_textures.iter().position(|candidate| *candidate == name).map(|i| i + 2)
}

/// Pack independently filtered tiles into one mip-safe power-of-two page.
/// Origins and wrapped gutters stay aligned at all retained levels.
pub fn write_packed(textures: &mut [Bitmap], room: &str, cfg: &Config) -> Result<(), String> {
    use crate::allocmap::{AllocationMap, AllocationRestrictions};
    let selected: Vec<usize> = textures.iter().enumerate()
        .filter_map(|(i, tex)| if selected(tex, cfg) { Some(i) } else { None }).collect();
    if selected.is_empty() { return Ok(()); }
    let mut candidates = Vec::new();
    for wi in 3..=12 { for hi in 3..=12 { candidates.push((1_i32 << wi, 1_i32 << hi)); } }
    candidates.sort_by_key(|&(w,h)| (i64::from(w) * i64::from(h), w.max(h), w));
    for (width, height) in candidates {
        if selected.iter().any(|&i| textures[i].width + 2*PADDING > width || textures[i].height + 2*PADDING > height) ||
           selected.iter().map(|&i| i64::from(textures[i].width + 2*PADDING) * i64::from(textures[i].height + 2*PADDING)).sum::<i64>() > i64::from(width) * i64::from(height) {
            continue;
        }
        if selected.len() == 2 {
            let a = &textures[selected[0]];
            let b = &textures[selected[1]];
            if a.width + b.width + 4*PADDING > width && a.height + b.height + 4*PADDING > height {
                continue;
            }
        }
        let restrictions = AllocationRestrictions { width: width / 4, height, x_align: 16,
            y_align: 1, align_to_size_multiple: false, k: 4 };
        let mut map = AllocationMap::new(&restrictions);
        let mut placements = Vec::new();
        let mut fit = true;
        for &i in &selected {
            match map.find_padded(&textures[i], i as i32, PADDING, 0) {
                Some(p) => placements.push(p),
                None => { fit = false; break; }
            }
        }
        if !fit { continue; }
        let mut page = Bitmap::new_blank(width, height, 0, false);
        for (&i, (x, y)) in selected.iter().zip(placements) {
            make_black_opaque(&mut textures[i]);
            textures[i].subx = x;
            textures[i].suby = y;
            write_wrapped(&mut page, &textures[i], x, y, PADDING);
        }
        let name = format!("{room}.miptex1");
        page.save_tga(&cfg.out_dir, &format!("{name}.tga"), cfg.flip_y_out);
        return write_pages(textures, &page, &name, cfg);
    }
    Err(format!("{room}: selected textures do not fit a mip-safe 4096-square page"))
}

fn pixel(bitmap: &Bitmap, x: i32, y: i32) -> u16 {
    let offset = (y * bitmap.cb_row + x * 2) as usize;
    u16::from_le_bytes([bitmap.pixels[offset], bitmap.pixels[offset + 1]])
}

fn put(bitmap: &mut Bitmap, x: i32, y: i32, value: u16) {
    let offset = (y * bitmap.cb_row + x * 2) as usize;
    bitmap.pixels[offset..offset + 2].copy_from_slice(&value.to_le_bytes());
}

pub fn opaque(bitmap: &Bitmap) -> bool {
    (0..bitmap.height).all(|y| (0..bitmap.width).all(|x| {
        let p = pixel(bitmap, x, y);
        p & 0x8000 == 0 || p == 0x8000
    }))
}

// Mip selection declares the material opaque. Textile's legacy transparent
// colour key maps very dark RGB555 pixels to zero; retain them as opaque black.
pub fn make_black_opaque(bitmap: &mut Bitmap) {
    for y in 0..bitmap.height {
        for x in 0..bitmap.width {
            if pixel(bitmap, x, y) == 0 {
                put(bitmap, x, y, 0x8000);
            }
        }
    }
}

pub fn write_wrapped(atlas: &mut Bitmap, source: &Bitmap, x: i32, y: i32, border: i32) {
    for dy in -border..source.height + border {
        for dx in -border..source.width + border {
            let sx = dx.rem_euclid(source.width);
            let sy = dy.rem_euclid(source.height);
            put(atlas, x + dx, y + dy, pixel(source, sx, sy));
        }
    }
}

fn linear(value: u16) -> f32 {
    let srgb = value as f32 / 31.0;
    if srgb <= 0.04045 { srgb / 12.92 } else { ((srgb + 0.055) / 1.055).powf(2.4) }
}

fn encode(value: f32) -> u16 {
    let srgb = if value <= 0.0031308 { value * 12.92 } else { 1.055 * value.powf(1.0 / 2.4) - 0.055 };
    (srgb.clamp(0.0, 1.0) * 31.0).round() as u16
}

pub fn write_pages(textures: &[Bitmap], base: &Bitmap, room: &str, cfg: &Config) -> Result<(), String> {
    let chosen: Vec<_> = textures.iter().filter(|tex| selected(tex, cfg)).collect();
    if chosen.is_empty() {
        return Ok(());
    }
    if base.width % PADDING != 0 || base.height % PADDING != 0 {
        return Err(format!("{} page dimensions must be divisible by {}", room, PADDING));
    }

    // Store filtered values in linear light between levels, so the chain does
    // not repeatedly quantize to the page's 5-bit channels.
    let mut filtered: Vec<Vec<[f32; 3]>> = chosen.iter().map(|tex| {
        (0..tex.height).flat_map(|y| (0..tex.width).map(move |x| {
            let p = pixel(tex, x, y);
            [linear((p >> 10) & 31), linear((p >> 5) & 31), linear(p & 31)]
        })).collect()
    }).collect();

    for level in 1..=LEVELS {
        let scale = 1 << level;
        let mut page = Bitmap::new_blank(base.width / scale, base.height / scale, 0, false);
        for (index, tex) in chosen.iter().enumerate() {
            let previous_width = (tex.width / (scale / 2)) as usize;
            let width = (tex.width / scale) as usize;
            let height = (tex.height / scale) as usize;
            let mut next = vec![[0.0; 3]; width * height];
            let mut tile = Bitmap::new_blank(width as i32, height as i32, 0, false);
            for y in 0..height {
                for x in 0..width {
                    let mut sum = [0.0; 3];
                    for dy in 0..2 {
                        for dx in 0..2 {
                            let sample = filtered[index][(2 * y + dy) * previous_width + 2 * x + dx];
                            for c in 0..3 { sum[c] += sample[c] * 0.25; }
                        }
                    }
                    next[y * width + x] = sum;
                    let rgb = (encode(sum[0]) << 10) | (encode(sum[1]) << 5) | encode(sum[2]);
                    put(&mut tile, x as i32, y as i32, if rgb == 0 { 0x8000 } else { rgb });
                }
            }
            write_wrapped(&mut page, &tile, tex.subx / scale, tex.suby / scale, PADDING / scale);
            filtered[index] = next;
        }
        page.save_tga(&cfg.out_dir, &format!("{}.mip{}.tga", room, level), cfg.flip_y_out);
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn packer_places_two_tiles_with_safe_gutters_at_each_level() {
        let dir = std::env::temp_dir().join(format!("wf-mip-packed-{}", std::process::id()));
        std::fs::create_dir_all(&dir).unwrap();
        let mut cfg = Config::default();
        cfg.mip_mapping = true;
        cfg.mip_textures = vec!["red.tga".into(), "blue.tga".into()];
        cfg.out_dir = dir.to_string_lossy().into_owned();
        cfg.flip_y_out = true;
        let mut textures = [Bitmap::new_blank(8, 8, 0, false), Bitmap::new_blank(8, 8, 0, false)];
        for (tex, name, color) in [(&mut textures[0], "red.tga", 0x7c00)] {
            tex.name = name.into();
            for y in 0..8 { for x in 0..8 { put(tex, x, y, color); } }
        }
        textures[1].name = "blue.tga".into();
        for y in 0..8 { for x in 0..8 { put(&mut textures[1], x, y, 0x001f); } }
        write_packed(&mut textures, "Perm", &cfg).unwrap();
        for level in 0..=LEVELS {
            let scale = 1 << level;
            let filename = if level == 0 { "Perm.miptex1.tga".into() } else { format!("Perm.miptex1.mip{level}.tga") };
            let bytes = std::fs::read(dir.join(&filename)).unwrap();
            let width = i32::from(u16::from_le_bytes([bytes[12], bytes[13]]));
            for (tex, color) in textures.iter().zip([0x7c00, 0x001f]) {
                let x = tex.subx / scale;
                let y = tex.suby / scale;
                for dx in [-1, 0] {
                    let pos = 18 + ((y * width + x + dx) * 2) as usize;
                    assert_eq!(u16::from_le_bytes([bytes[pos], bytes[pos + 1]]), color);
                }
            }
            std::fs::remove_file(dir.join(filename)).unwrap();
        }
        std::fs::remove_dir(dir).unwrap();
    }

    #[test]
    fn separate_tiles_keep_their_own_wrapped_edges_on_every_level() {
        let dir = std::env::temp_dir().join(format!("wf-mip-{}", std::process::id()));
        std::fs::create_dir_all(&dir).unwrap();
        let mut cfg = Config::default();
        cfg.mip_mapping = true;
        cfg.mip_textures = vec!["red.tga".into(), "blue.tga".into()];
        cfg.out_dir = dir.to_string_lossy().into_owned();
        cfg.flip_y_out = true;

        let mut red = Bitmap::new_blank(8, 8, 0, false);
        red.name = "red.tga".into();
        red.subx = 8;
        red.suby = 8;
        let mut blue = Bitmap::new_blank(8, 8, 0, false);
        blue.name = "blue.tga".into();
        blue.subx = 32;
        blue.suby = 8;
        for y in 0..8 {
            for x in 0..8 {
                put(&mut red, x, y, 0x7c00);
                put(&mut blue, x, y, 0x001f);
            }
        }
        let atlas = Bitmap::new_blank(64, 32, 0, false);
        write_pages(&[red, blue], &atlas, "Perm", &cfg).unwrap();

        for level in 1..=LEVELS {
            let scale = 1 << level;
            let data = std::fs::read(dir.join(format!("Perm.mip{}.tga", level))).unwrap();
            let width = 64 / scale;
            let get = |x: i32, y: i32| {
                let offset = 18 + ((y * width + x) * 2) as usize;
                u16::from_le_bytes([data[offset], data[offset + 1]])
            };
            let red_x = 8 / scale;
            let blue_x = 32 / scale;
            let y = 8 / scale;
            assert_eq!(get(red_x, y), 0x7c00);
            assert_eq!(get(red_x - 1, y), 0x7c00);
            assert_eq!(get(blue_x, y), 0x001f);
            assert_eq!(get(blue_x - 1, y), 0x001f);
            std::fs::remove_file(dir.join(format!("Perm.mip{}.tga", level))).unwrap();
        }
        std::fs::remove_dir(dir).unwrap();
    }

    #[test]
    fn filtering_averages_in_linear_light() {
        let half = encode((linear(0) + linear(31)) / 2.0);
        assert_eq!(half, 23);
    }
}
