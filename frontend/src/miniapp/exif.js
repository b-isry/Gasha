// Minimal in-memory JPEG EXIF reader: device, date/time and GPS.
// Reads only the file header in RAM; nothing is uploaded or stored.

const TYPE_SIZE = { 1: 1, 2: 1, 3: 2, 4: 4, 5: 8, 7: 1, 9: 4, 10: 8 };

export async function readExif(blob) {
  const buf = await blob.slice(0, 256 * 1024).arrayBuffer();
  const view = new DataView(buf);
  if (view.byteLength < 4 || view.getUint16(0) !== 0xffd8) return null; // not a JPEG
  let off = 2;
  while (off + 10 <= view.byteLength) {
    const marker = view.getUint16(off);
    const size = view.getUint16(off + 2);
    if (marker === 0xffe1 && view.getUint32(off + 4) === 0x45786966) {
      try {
        return parseTiff(view, off + 10);
      } catch {
        return { unreadable: true };
      }
    }
    if ((marker & 0xff00) !== 0xff00 || marker === 0xffda) break;
    off += 2 + size;
  }
  return null;
}

function parseTiff(view, start) {
  const little = view.getUint16(start) === 0x4949;
  const len = view.byteLength - start;
  const u16 = (o) => view.getUint16(start + o, little);
  const u32 = (o) => view.getUint32(start + o, little);
  const i32 = (o) => view.getInt32(start + o, little);

  function readValue(type, count, at) {
    if (at + (TYPE_SIZE[type] || 1) * count > len) return undefined;
    if (type === 2) {
      let s = '';
      for (let i = 0; i < count; i++) {
        const c = view.getUint8(start + at + i);
        if (c === 0) break;
        s += String.fromCharCode(c);
      }
      return s.trim();
    }
    const out = [];
    for (let i = 0; i < count; i++) {
      if (type === 3) out.push(u16(at + i * 2));
      else if (type === 4) out.push(u32(at + i * 4));
      else if (type === 5) out.push(u32(at + i * 8) / (u32(at + i * 8 + 4) || 1));
      else if (type === 10) out.push(i32(at + i * 8) / (i32(at + i * 8 + 4) || 1));
      else return undefined;
    }
    return count === 1 ? out[0] : out;
  }

  function readIfd(ifdOff) {
    const tags = {};
    if (!ifdOff || ifdOff + 2 > len) return tags;
    const n = u16(ifdOff);
    for (let i = 0; i < n; i++) {
      const e = ifdOff + 2 + i * 12;
      if (e + 12 > len) break;
      const tag = u16(e);
      const type = u16(e + 2);
      const count = u32(e + 4);
      const inline = (TYPE_SIZE[type] || 1) * count <= 4;
      tags[tag] = readValue(type, count, inline ? e + 8 : u32(e + 8));
    }
    return tags;
  }

  const ifd0 = readIfd(u32(4));
  const exif = readIfd(ifd0[0x8769]);
  const gpsTags = readIfd(ifd0[0x8825]);

  let gps = null;
  const lat = toDegrees(gpsTags[2], gpsTags[1]);
  const lon = toDegrees(gpsTags[4], gpsTags[3]);
  if (lat !== null && lon !== null && !(lat === 0 && lon === 0)) gps = { lat, lon };

  return {
    make: ifd0[0x010f] || '',
    model: ifd0[0x0110] || '',
    software: ifd0[0x0131] || '',
    dateTime: exif[0x9003] || ifd0[0x0132] || '',
    gps,
  };
}

function toDegrees(dms, ref) {
  if (!Array.isArray(dms) || dms.length < 3 || dms.some((x) => !Number.isFinite(x))) return null;
  const deg = dms[0] + dms[1] / 60 + dms[2] / 3600;
  return ref === 'S' || ref === 'W' ? -deg : deg;
}

// Re-encode through <canvas> in RAM. Pixels only: all EXIF/GPS/maker data is dropped.
export async function stripMetadata(file, maxSide = 4096) {
  const bitmap = await createImageBitmap(file, { imageOrientation: 'from-image' });
  const scale = Math.min(1, maxSide / Math.max(bitmap.width, bitmap.height));
  const canvas = document.createElement('canvas');
  canvas.width = Math.round(bitmap.width * scale);
  canvas.height = Math.round(bitmap.height * scale);
  canvas.getContext('2d').drawImage(bitmap, 0, 0, canvas.width, canvas.height);
  bitmap.close();
  const blob = await new Promise((resolve, reject) =>
    canvas.toBlob((b) => (b ? resolve(b) : reject(new Error('encode failed'))), 'image/jpeg', 0.92),
  );
  canvas.width = 0;
  canvas.height = 0;
  return blob;
}
