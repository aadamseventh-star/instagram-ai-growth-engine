cd /tmp/claude-0/s/510326902615/scratchpad/b6
f=$1; until bash finish.sh $f > $f/finish.log 2>&1; do grep -q "not joined" $f/finish.log || break; sleep 10; done; cat $f/finish.log
python3 qa.py $f
