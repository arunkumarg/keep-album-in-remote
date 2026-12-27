import Foundation
import Vision
import ImageIO
// One JSON line per photo: overall rating, utility picture or not, and each face's size, quality, turn and eye opening.
let paths = try! String(contentsOfFile: CommandLine.arguments[1], encoding: .utf8).split(separator: "\n").map(String.init)
let lock = NSLock(); let sem = DispatchSemaphore(value: 4); let g = DispatchGroup(); let q = DispatchQueue(label: "q", attributes: .concurrent)
func emit(_ d: [String: Any]) { if let j = try? JSONSerialization.data(withJSONObject: d) { lock.lock(); FileHandle.standardOutput.write(j + Data([10])); lock.unlock() } }
func open(_ r: VNFaceLandmarkRegion2D?, _ s: CGSize) -> Double { guard let r = r, r.pointCount > 3 else { return -1 }; let p = r.pointsInImage(imageSize: s); let w = p.map{$0.x}.max()! - p.map{$0.x}.min()!, h = p.map{$0.y}.max()! - p.map{$0.y}.min()!; return w > 0 ? Double(h/w) : -1 }
for p in paths { sem.wait(); q.async(group: g) { autoreleasepool { defer { sem.signal() }
  guard let s = CGImageSourceCreateWithURL(URL(fileURLWithPath: p) as CFURL, nil), let im = CGImageSourceCreateThumbnailAtIndex(s, 0, [kCGImageSourceCreateThumbnailFromImageAlways: true, kCGImageSourceCreateThumbnailWithTransform: true, kCGImageSourceThumbnailMaxPixelSize: 1024] as CFDictionary) else { emit(["p": p, "err": "open"]); return }
  let a = VNCalculateImageAestheticsScoresRequest(); let f = VNDetectFaceCaptureQualityRequest(); let l = VNDetectFaceLandmarksRequest()
  let h = VNImageRequestHandler(cgImage: im, options: [:]); do { try h.perform([a, f]); l.inputFaceObservations = f.results; try h.perform([l]) } catch { emit(["p": p, "err": "\(error)"]); return }
  let sz = CGSize(width: im.width, height: im.height); var F: [[String: Any]] = []
  for (i, o) in (f.results ?? []).enumerated() { let m = i < (l.results?.count ?? 0) ? l.results![i].landmarks : nil
    F.append(["a": Double(o.boundingBox.width*o.boundingBox.height), "q": Double(o.faceCaptureQuality ?? -1), "yaw": o.yaw?.doubleValue ?? 0, "eye": max(open(m?.leftEye, sz), open(m?.rightEye, sz))]) }
  let r = a.results?.first; emit(["p": p, "score": Double(r?.overallScore ?? -9), "util": r?.isUtility ?? false, "faces": F])
} } }
g.wait()
