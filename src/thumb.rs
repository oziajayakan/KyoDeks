use eframe::egui::ColorImage;
use windows::{core::HSTRING, Win32::{Media::MediaFoundation::*, System::Com::*}};

/// Ambil satu frame video lewat Media Foundation (dekoder yang sama dengan pemutar).
pub fn frame(path: &str) -> Option<ColorImage> {
    unsafe {
        let _ = CoInitializeEx(None, COINIT_MULTITHREADED);
        MFStartup(MF_VERSION, MFSTARTUP_FULL).ok()?;
        let mut a = None;
        MFCreateAttributes(&mut a, 1).ok()?;
        let a = a?;
        a.SetUINT32(&MF_SOURCE_READER_ENABLE_VIDEO_PROCESSING, 1).ok()?;
        let r = MFCreateSourceReaderFromURL(&HSTRING::from(path), &a).ok()?;
        let s = MF_SOURCE_READER_FIRST_VIDEO_STREAM.0 as u32;
        let t = MFCreateMediaType().ok()?;
        t.SetGUID(&MF_MT_MAJOR_TYPE, &MFMediaType_Video).ok()?;
        t.SetGUID(&MF_MT_SUBTYPE, &MFVideoFormat_RGB32).ok()?;
        r.SetCurrentMediaType(s, None, &t).ok()?;
        let out = r.GetCurrentMediaType(s).ok()?;
        let size = out.GetUINT64(&MF_MT_FRAME_SIZE).ok()?;
        let (w, h) = ((size >> 32) as usize, size as u32 as usize);
        let stride = out.GetUINT32(&MF_MT_DEFAULT_STRIDE).map(|v| v as i32).unwrap_or(w as i32 * 4);
        // lewati awal video yang sering hitam
        let mut sample = None;
        for _ in 0..45 {
            let (mut flags, mut next) = (0u32, None);
            r.ReadSample(s, 0, None, Some(&mut flags), None, Some(&mut next)).ok()?;
            if next.is_some() { sample = next; }
            if flags & MF_SOURCE_READERF_ENDOFSTREAM.0 as u32 != 0 { break; }
        }
        let buf = sample?.ConvertToContiguousBuffer().ok()?;
        let (mut ptr, mut len) = (std::ptr::null_mut(), 0u32);
        buf.Lock(&mut ptr, None, Some(&mut len)).ok()?;
        let data = std::slice::from_raw_parts(ptr, len as usize);
        let st = stride.unsigned_abs() as usize;
        let (nw, nh) = (640.min(w), 640.min(w) * h / w.max(1));
        let mut px = Vec::with_capacity(nw * nh * 4);
        for y in 0..nh {
            let mut sy = y * h / nh;
            if stride < 0 { sy = h - 1 - sy; }
            for x in 0..nw {
                let i = sy * st + (x * w / nw) * 4;
                let p = data.get(i..i + 3)?;
                px.extend_from_slice(&[p[2], p[1], p[0], 255]);
            }
        }
        let _ = buf.Unlock();
        Some(ColorImage::from_rgba_unmultiplied([nw, nh], &px))
    }
}

/// Versi sangat kecil dan diburamkan, untuk latar efek kaca.
pub fn blur(img: &ColorImage) -> ColorImage {
    let (w, h) = (64usize, 40usize);
    let [iw, ih] = img.size;
    let mut px: Vec<[u32; 3]> = (0..w * h).map(|i| { let p = img.pixels[(i / w * ih / h) * iw + i % w * iw / w]; [p.r() as u32, p.g() as u32, p.b() as u32] }).collect();
    for _ in 0..4 {
        px = (0..w * h).map(|i| {
            let (x, y) = ((i % w) as i32, (i / w) as i32);
            let mut sum = [0; 3];
            for dy in -2..=2 { for dx in -2..=2 {
                let p = px[(y + dy).clamp(0, h as i32 - 1) as usize * w + (x + dx).clamp(0, w as i32 - 1) as usize];
                for k in 0..3 { sum[k] += p[k]; }
            } }
            sum.map(|v| v / 25)
        }).collect();
    }
    ColorImage { size: [w, h], pixels: px.iter().map(|p| eframe::egui::Color32::from_rgb(p[0] as u8, p[1] as u8, p[2] as u8)).collect() }
}
