class OopsGrep < Formula
  desc "Find potential credentials in local files and report them safely"
  homepage "https://github.com/stearz/oops-grep"
  version "1.0.0"
  license "MIT"

  on_macos do
    on_arm do
      url "https://github.com/stearz/oops-grep/releases/download/v1.0.0/oops-grep-macos-arm64.tar.gz"
      sha256 "02f7b4c0b58d0dcecd608cb9b0f60cac47e3aa95a9bf743370f5aee55ed74ea8"
    end
    on_intel do
      url "https://github.com/stearz/oops-grep/releases/download/v1.0.0/oops-grep-macos-amd64.tar.gz"
      sha256 "11d9dd4930e9eb0da388cf27d70afeee0161454fd892308b36365e599da95d52"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/stearz/oops-grep/releases/download/v1.0.0/oops-grep-linux-arm64.tar.gz"
      sha256 "9f23a7244c0e758d46208672971a68b1d7e01b3e0b93241d815ec99989c97c94"
    end
    on_intel do
      url "https://github.com/stearz/oops-grep/releases/download/v1.0.0/oops-grep-linux-amd64.tar.gz"
      sha256 "e3f3bd5edfa5e8bcb92b988b3940c71c9ad552ff12acba7a89e48f10c59c162b"
    end
  end

  def install
    bin.install "oops-grep"
  end

  test do
    (testpath/".env").write "APP_PASSWORD=synthetic-formula-fixture\n"
    report = shell_output("#{bin}/oops-grep --project-only --path .")
    assert_match "1 potential finding", report
    assert_match "APP_PASSWORD=****", report
    refute_match "synthetic-formula-fixture", report
  end
end
