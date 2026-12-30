mk2 () 
{ 
    mkdir -p $1/src;
    cp stick/index.html base/render.mjs $1/;
    ln -sfn ../../old/.claude/kit/node_modules $1/node_modules;
    cp stick/main.js stick/stick.js $1/src/;
    cp $1/film.body.js $1/src/film.js;
    echo "// DURATION = $(grep -oP 'DURATION = \K[\d.]+' $1/film.body.js)" > $1/src/shots.js
}
