import Foundation
import Vision
import ImageIO
// For each person found: is there a face, how good is it, and how washed out is the head area?
let paths = try! String(contentsOfFile: CommandLine.arguments[1], encoding: .utf8).split(separator: "\n").map(String.init)
let lock = NSLock(); let sem = DispatchSemaphore(value: 6); let g = DispatchGroup(); let q = DispatchQueue(label: "h", attributes: .concurrent)
func emit(_ d: [String: Any]) { if let j = try? JSONSerialization.data(withJSONObject: d) { lock.lock(); FileHandle.standardOutput.write(j + Data([10])); lock.unlock() } }
for p in paths { sem.wait(); q.async(group: g) { autoreleasepool { defer { sem.signal() }
  guard let s = CGImageSourceCreateWithURL(URL(fileURLWithPath: p) as CFURL, nil), let im = CGImageSourceCreateThumbnailAtIndex(s, 0, [kCGImageSourceCreateThumbnailFromImageAlways: true, kCGImageSourceCreateThumbnailWithTransform: true, kCGImageSourceThumbnailMaxPixelSize: 1024] as CFDictionary) else { emit(["p": p, "err": 1]); return }
  let w = im.width, h = im.height; var px = [UInt8](repeating: 0, count: w*h)
  let c = CGContext(data: &px, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w, space: CGColorSpaceCreateDeviceGray(), bitmapInfo: 0)!; c.draw(im, in: CGRect(x: 0, y: 0, width: w, height: h))
  func st(_ r: CGRect) -> [Double] { var v: [UInt8] = []; let x0 = max(0, Int(r.minX*Double(w))), x1 = min(w, Int(r.maxX*Double(w))), y0 = max(0, Int((1-r.maxY)*Double(h))), y1 = min(h, Int((1-r.minY)*Double(h)))
    if x1-x0 < 6 || y1-y0 < 6 { return [] }; for y in y0..<y1 { v += px[(y*w+x0)..<(y*w+x1)] }; v.sort(); return [Double(v[v.count/20]), Double(v[v.count/2]), Double(v[v.count*19/20])] }
  let b = VNDetectHumanRectanglesRequest(); b.upperBodyOnly = true; let f = VNDetectFaceCaptureQualityRequest()
  do { try VNImageRequestHandler(cgImage: im, options: [:]).perform([b, f]) } catch { emit(["p": p, "err": 2]); return }
  let F = f.results ?? []; var P: [[String: Any]] = []
  for o in (b.results ?? []) where o.confidence > 0.5 { let r = o.boundingBox; let head = CGRect(x: r.minX + r.width*0.2, y: r.maxY - r.height*0.42, width: r.width*0.6, height: r.height*0.42)
    P.append(["a": Double(r.width*r.height), "face": F.contains { r.contains(CGPoint(x: $0.boundingBox.midX, y: $0.boundingBox.midY)) }, "head": st(head), "body": st(CGRect(x: r.minX, y: r.minY, width: r.width, height: r.height*0.55)), "box": [r.minX, r.minY, r.width, r.height].map(Double.init)]) }
  emit(["p": p, "people": P, "faces": F.map { ["a": Double($0.boundingBox.width*$0.boundingBox.height), "q": Double($0.faceCaptureQuality ?? -1), "s": st($0.boundingBox)] as [String: Any] }])
} } }
g.wait()
