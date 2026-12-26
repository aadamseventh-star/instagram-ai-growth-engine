# yput.sh <film> <upload_id>: send the checked YouTube file to an open session, print id and status
cd /tmp/claude-0/s/510326902615/scratchpad/b6
curl -sS -m 115 -X PUT -H "Content-Type: video/mp4" --data-binary @out/$1-youtube.mp4 -o $1/yt-upload.json -w "HTTP %{http_code} up %{size_upload}\n" "https://www.googleapis.com/upload/youtube/v3/videos?notifySubscribers=true&part=snippet%2Cstatus&uploadType=resumable&upload_id=$2"
python3 -c "import json;d=json.load(open('$1/yt-upload.json'));print(d.get('id'),d.get('snippet',{}).get('title'),d.get('status'),d.get('error'))"
