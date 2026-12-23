cask "darniri" do
  version "1.3.2"
  sha256 "0572735bb5e2e7ba10e9bffa6bcea5a52141fae29198b9a7a1d39203b1da8598"

  url "https://github.com/stearz/Darniri/releases/download/v1.3.2/Darniri-arm64.zip"
  name "Darniri"
  desc "Scrolling-column window manager"
  homepage "https://github.com/stearz/Darniri"

  depends_on arch: :arm64
  depends_on macos: :sequoia

  app "Darniri.app"
  binary "#{appdir}/Darniri.app/Contents/Resources/darniri", target: "Darniri"
end
