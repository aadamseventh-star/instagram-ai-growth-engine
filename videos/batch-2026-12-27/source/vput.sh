# vput.sh <file> <signed url>: resumable upload to the vidIQ library
N=$(stat -c %s "$1"); X=$(curl -sS -g -m 60 -o /dev/null -D - -X POST -H "x-goog-resumable: start" -H "x-upload-content-type: video/mp4" -H "x-upload-content-length: $N" -H "Content-Length: 0" "$2" | tr -d '\r' | grep -i '^location:' | sed 's/^[^:]*: *//')
[ -n "$X" ] || { echo "no session for $1"; exit 1; }; curl -sS -g -m 110 -o /dev/null -w "$(basename $1) HTTP %{http_code} %{size_upload}\n" -X PUT -T "$1" "$X"
