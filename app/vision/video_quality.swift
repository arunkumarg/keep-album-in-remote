import Foundation
import Vision
import AVFoundation
import ImageIO
import UniformTypeIdentifiers
// Rates 3 frames of each video and saves the middle one. One file is opened at a time; rating overlaps.
let paths = try! String(contentsOfFile: CommandLine.arguments[1], encoding: .utf8).split(separator: "\n").map(String.init); let dir = CommandLine.arguments[2]
let lock = NSLock(); let sem = DispatchSemaphore(value: 3); let g = DispatchGroup(); let q = DispatchQueue(label: "v", attributes: .concurrent)
func emit(_ d: [String: Any]) { if let j = try? JSONSerialization.data(withJSONObject: d) { lock.lock(); FileHandle.standardOutput.write(j + Data([10])); lock.unlock() } }
func sharp(_ im: CGImage) -> [Double] { let w = 320, h = max(8, 320*im.height/im.width); var p = [UInt8](repeating: 0, count: w*h); let c = CGContext(data: &p, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w, space: CGColorSpaceCreateDeviceGray(), bitmapInfo: 0)!; c.interpolationQuality = .medium; c.draw(im, in: CGRect(x: 0, y: 0, width: w, height: h))
  var s = 0.0, t = 0.0, m = 0.0, n = 0.0; for y in 1..<h-1 { for x in 1..<w-1 { let i = y*w+x; let v = 4*Double(p[i])-Double(p[i-1])-Double(p[i+1])-Double(p[i-w])-Double(p[i+w]); s += v; t += v*v; m += Double(p[i]); n += 1 } }; return [t/n-(s/n)*(s/n), m/n] }
for (k, p) in paths.enumerated() { sem.wait(); q.async(group: g) { autoreleasepool { defer { sem.signal() }
  let a = AVURLAsset(url: URL(fileURLWithPath: p)); let d = a.duration.seconds; let gen = AVAssetImageGenerator(asset: a); gen.appliesPreferredTrackTransform = true; gen.maximumSize = CGSize(width: 1024, height: 1024); gen.requestedTimeToleranceBefore = CMTime(seconds: 1, preferredTimescale: 600); gen.requestedTimeToleranceAfter = CMTime(seconds: 1, preferredTimescale: 600)
  var S: [Double] = [], H: [Double] = [], M: [Double] = [], F = 0
  for (i, f) in [0.12, 0.5, 0.88].enumerated() { guard let im = try? gen.copyCGImage(at: CMTime(seconds: d*f, preferredTimescale: 600), actualTime: nil) else { continue }
    let r = VNCalculateImageAestheticsScoresRequest(), fr = VNDetectFaceRectanglesRequest(); try? VNImageRequestHandler(cgImage: im, options: [:]).perform([r, fr]); S.append(Double(r.results?.first?.overallScore ?? 0)); F = max(F, fr.results?.count ?? 0); let z = sharp(im); H.append(z[0]); M.append(z[1])
    if i == 1, let o = CGImageDestinationCreateWithURL(URL(fileURLWithPath: "\(dir)/\(k).jpg") as CFURL, UTType.jpeg.identifier as CFString, 1, nil) { CGImageDestinationAddImage(o, im, [kCGImageDestinationImageMaxPixelSize: 320] as CFDictionary); CGImageDestinationFinalize(o) } }
  emit(["p": p, "k": k, "d": d, "s": S, "h": H, "m": M, "f": F]) } } }
g.wait()
