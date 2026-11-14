import Foundation
let input = FileHandle.standardInput.readDataToEndOfFile()
let values = try JSONSerialization.jsonObject(with: input) as! [String]
let output = values.map { value in
    value.applyingTransform(StringTransform("Traditional-Simplified"), reverse: false) ?? value
}
let data = try JSONSerialization.data(withJSONObject: output)
FileHandle.standardOutput.write(data)
