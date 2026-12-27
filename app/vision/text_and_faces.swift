import Foundation
import Vision
import ImageIO
// One JSON line per image: text amount, faces, scene labels. Runs on this Mac only.
let paths = try! String(contentsOfFile: CommandLine.arguments[1], encoding: .utf8).split(separator: "\n").map(String.init)
let lock = NSLock(); let sem = DispatchSemaphore(value: 6); let group = DispatchGroup(); let q = DispatchQueue(label: "v", attributes: .concurrent)
func emit(_ d: [String: Any]) { if let j = try? JSONSerialization.data(withJSONObject: d) { lock.lock(); FileHandle.standardOutput.write(j + Data([10])); lock.unlock() } }
for p in paths {
  guard let data = FileManager.default.contents(atPath: p) else { emit(["p": p, "err": "read"]); continue }
  sem.wait()
  q.async(group: group) { autoreleasepool {
    defer { sem.signal() }
    guard let s = CGImageSourceCreateWithData(data as CFData, nil), let im = CGImageSourceCreateThumbnailAtIndex(s, 0, [kCGImageSourceCreateThumbnailFromImageAlways: true, kCGImageSourceCreateThumbnailWithTransform: true, kCGImageSourceThumbnailMaxPixelSize: 1280] as CFDictionary) else { emit(["p": p, "err": "decode"]); return }
    let t = VNRecognizeTextRequest(); t.recognitionLevel = .fast; t.usesLanguageCorrection = false
    let f = VNDetectFaceRectanglesRequest(); let c = VNClassifyImageRequest(); let r = VNDetectTextRectanglesRequest()
    do { try VNImageRequestHandler(cgImage: im, options: [:]).perform([t, f, c, r]) } catch { emit(["p": p, "err": "\(error)"]); return }
    let ob = (t.results ?? []).filter { $0.confidence >= 0.3 }; let words = ob.compactMap { $0.topCandidates(1).first?.string }.joined(separator: " ")
    emit(["p": p, "w": im.width, "h": im.height, "chars": words.filter { $0.isLetter || $0.isNumber }.count, "area": ob.reduce(0.0) { $0 + Double($1.boundingBox.width * $1.boundingBox.height) },
      "rect": (r.results ?? []).reduce(0.0) { $0 + Double($1.boundingBox.width * $1.boundingBox.height) }, "faces": f.results?.count ?? 0, "face": (f.results ?? []).map { Double($0.boundingBox.width * $0.boundingBox.height) }.max() ?? 0, "text": String(words.prefix(160)),
      "lab": Dictionary(uniqueKeysWithValues: (c.results ?? []).filter { $0.confidence > 0.3 }.prefix(8).map { ($0.identifier, Double($0.confidence)) })])
  } }
}
group.wait()
