cask "darniri" do
  version "1.3.1"
  sha256 "5d65d65ba6356a0afc862fbb3ed3748fe9e15bc29d765d14b5979d71db101ff5"

  url "https://github.com/stearz/Darniri/releases/download/v1.3.1/Darniri-arm64.zip"
  name "Darniri"
  desc "Scrolling-column window manager"
  homepage "https://github.com/stearz/Darniri"

  depends_on arch: :arm64
  depends_on macos: :sequoia

  app "Darniri.app"
  binary "#{appdir}/Darniri.app/Contents/Resources/darniri", target: "Darniri"
end
