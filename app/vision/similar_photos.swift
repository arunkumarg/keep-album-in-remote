import Foundation
import Vision
import ImageIO
// Uses small copies (260 pixels), because the limits in rate.py were tuned on that size.
// Compares each photo with the next 8 in its run. Prints: run, i, j, distance (small = alike).
let rows = try! String(contentsOfFile: CommandLine.arguments[1], encoding: .utf8).split(separator: "\n").map { $0.split(separator: "\t").map(String.init) }
var runs: [[String]] = []; var ids: [String] = []
for r in rows { if ids.last != r[0] { ids.append(r[0]); runs.append([]) }; runs[runs.count-1].append(r[2]) }
func small(_ p: String) -> CGImage? { guard let s = CGImageSourceCreateWithURL(URL(fileURLWithPath: p) as CFURL, nil) else { return nil }; return CGImageSourceCreateThumbnailAtIndex(s, 0, [kCGImageSourceCreateThumbnailFromImageAlways: true, kCGImageSourceCreateThumbnailWithTransform: true, kCGImageSourceThumbnailMaxPixelSize: 260] as CFDictionary) }
let lock = NSLock(); let sem = DispatchSemaphore(value: 4); let g = DispatchGroup(); let q = DispatchQueue(label: "n", attributes: .concurrent)
for (k, run) in runs.enumerated() { sem.wait(); q.async(group: g) { defer { sem.signal() }
  var F: [VNFeaturePrintObservation?] = []
  for p in run { autoreleasepool { let r = VNGenerateImageFeaturePrintRequest(); r.imageCropAndScaleOption = .scaleFill; if let im = small(p) { try? VNImageRequestHandler(cgImage: im, options: [:]).perform([r]) }; F.append(r.results?.first) } }
  var s = ""; for i in 0..<run.count { for j in stride(from: i+1, to: min(run.count, i+9), by: 1) { var d: Float = 9; if let a = F[i], let b = F[j] { try? a.computeDistance(&d, to: b) }; s += "\(ids[k])\t\(i)\t\(j)\t\(d)\n" } }
  s += "\(ids[k])\tdone\t\(run.count)\t0\n"; lock.lock(); FileHandle.standardOutput.write(s.data(using: .utf8)!); lock.unlock() } }
g.wait()
