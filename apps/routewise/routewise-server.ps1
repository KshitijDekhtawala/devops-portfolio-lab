$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$public = Join-Path $root "public"
$listener = [System.Net.Sockets.TcpListener]::new([System.Net.IPAddress]::Loopback, 3000)
$listener.Start()
Write-Host "Routewise is running on http://localhost:3000"

function Get-ContentType($path) {
  switch ([System.IO.Path]::GetExtension($path).ToLowerInvariant()) {
    ".html" { return "text/html; charset=utf-8" }
    ".css" { return "text/css; charset=utf-8" }
    ".js" { return "application/javascript; charset=utf-8" }
    default { return "text/plain; charset=utf-8" }
  }
}

function Write-Response($stream, $status, $contentType, $body) {
  $bytes = [System.Text.Encoding]::UTF8.GetBytes($body)
  $headers = "HTTP/1.1 $status`r`nContent-Type: $contentType`r`nContent-Length: $($bytes.Length)`r`nConnection: close`r`n`r`n"
  $headerBytes = [System.Text.Encoding]::ASCII.GetBytes($headers)
  $stream.Write($headerBytes, 0, $headerBytes.Length)
  $stream.Write($bytes, 0, $bytes.Length)
}

try {
  while ($true) {
    $client = $listener.AcceptTcpClient()
    $stream = $client.GetStream()
    $reader = [System.IO.StreamReader]::new($stream)
    $requestLine = $reader.ReadLine()
    while (($line = $reader.ReadLine()) -ne "") {}

    $parts = $requestLine.Split(" ")
    $target = $parts[1]
    $path = $target.Split("?")[0]

    if ($path -eq "/api/airports") {
      $body = '{"india":[{"code":"DEL","city":"Delhi"},{"code":"BOM","city":"Mumbai"},{"code":"BLR","city":"Bengaluru"},{"code":"HYD","city":"Hyderabad"},{"code":"MAA","city":"Chennai"},{"code":"AMD","city":"Ahmedabad"}],"canada":[{"code":"YYZ","city":"Toronto"},{"code":"YVR","city":"Vancouver"},{"code":"YUL","city":"Montreal"},{"code":"YYC","city":"Calgary"},{"code":"YEG","city":"Edmonton"}]}'
      Write-Response $stream "200 OK" "application/json; charset=utf-8" $body
    }
    elseif ($path -eq "/api/search") {
      $body = '{"mode":"demo","results":[{"airline":"Turkish Airlines","price":987,"currency":"CAD","durationLabel":"26h 45m","stops":1,"baggageIncluded":true,"warning":null,"segments":[{"from":"DEL","to":"IST"},{"from":"IST","to":"YVR"}]},{"airline":"Qatar Airways","price":1096,"currency":"CAD","durationLabel":"23h 35m","stops":1,"baggageIncluded":true,"warning":null,"segments":[{"from":"DEL","to":"DOH"},{"from":"DOH","to":"YUL"}]},{"airline":"Lufthansa","price":1019,"currency":"CAD","durationLabel":"26h 0m","stops":2,"baggageIncluded":false,"warning":"Checked bag may cost extra","segments":[{"from":"BOM","to":"MUC"},{"from":"MUC","to":"FRA"},{"from":"FRA","to":"YYZ"}]}]}'
      Write-Response $stream "200 OK" "application/json; charset=utf-8" $body
    }
    else {
      if ($path -eq "/") { $path = "/index.html" }
      $file = Join-Path $public $path.TrimStart("/")
      if (Test-Path $file) {
        $body = Get-Content -Raw $file
        Write-Response $stream "200 OK" (Get-ContentType $file) $body
      }
      else {
        Write-Response $stream "404 Not Found" "text/plain; charset=utf-8" "Not found"
      }
    }

    $reader.Dispose()
    $stream.Dispose()
    $client.Dispose()
  }
}
finally {
  $listener.Stop()
}
