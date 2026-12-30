<?php
/** Server-rendered sections, each available through one block, so it can be moved in the Site Editor. */
if ( ! defined( 'ABSPATH' ) ) { exit; }

/* ---------- small helpers ---------- */
function a7_topics() {
	return array(
		'economics'     => 'Prices, savings, wages and markets, explained from the kitchen table outward.',
		'kerala'        => 'The state’s money, work, land and people, studied with its own records.',
		'society'       => 'How households, schools and generations change when the economy does.',
		'public-policy' => 'What governments decide, what it costs, and what could be done instead.',
		'theory'        => 'Ideas from economics, each one tied to something you can see from your window.',
		'research'      => 'Longer data studies with sources, methods and limits stated.',
		'early-posts'   => 'Notes, reposts and general-knowledge lists from 2013 to 2020, kept at their original addresses.',
	);
}
function a7_topic_text( $s ) { return a7_topics()[ $s ] ?? ''; }
function a7_topic( $id ) {
	$cats = get_the_category( $id ); $want = get_post_meta( $id, 'a7_topic', true ); $c = $cats[0] ?? null;
	foreach ( $cats as $x ) { if ( $x->slug === $want ) { $c = $x; } }
	return $c ? array( 'slug' => $c->slug, 'name' => $c->name, 'url' => get_category_link( $c ) ) : array( 'slug' => '', 'name' => 'Article', 'url' => home_url( '/' ) );
}
function a7_page( $slug ) { return home_url( "/$slug/" ); }
/** Long titles are shown whole, broken at their own colon or dash into a line and a sub-line. */
function a7_title( $id ) {
	$t = get_the_title( $id );
	if ( '' === trim( wp_strip_all_tags( $t ) ) ) { return 'Untitled note, ' . esc_html( get_the_date( 'j F Y', $id ) ); }
	if ( mb_strlen( $t ) > 58 && preg_match( '/^(.{12,}?)(:| —| –|(?<=\?)) (.{12,})$/u', $t, $m ) ) { return $m[1] . ( ':' === $m[2] ? '<span class="vh">:</span>' : ( '' === $m[2] ? '' : '<span class="vh"> – </span>' ) ) . ' <span class="sub">' . mb_strtoupper( mb_substr( $m[3], 0, 1 ) ) . mb_substr( $m[3], 1 ) . '</span>'; }
	return $t;
}
function a7_date( $id, $f = 'j M Y' ) { return '<time datetime="' . esc_attr( get_the_date( 'Y-m-d', $id ) ) . '">' . esc_html( get_the_date( $f, $id ) ) . '</time>'; }
function a7_mins( $id ) { return a7_minutes( $id ) . ' min'; }
function a7_img( $id, $size = 'a7-wide', $sizes = '(min-width:1100px) 60vw, 100vw', $first = false ) {
	$a = array( 'sizes' => $sizes, 'decoding' => 'async' );
	if ( $first ) { $a += array( 'loading' => 'eager', 'fetchpriority' => 'high' ); } else { $a['loading'] = 'lazy'; }
	return get_the_post_thumbnail( $id, $size, $a );
}
function a7_dek( $id ) { $p = get_post( $id ); return $p->post_excerpt ? esc_html( $p->post_excerpt ) : ''; }
function a7_ok( $id ) { return 'publish' === get_post_status( $id ); }
/** Published articles, without the early imports. */
function a7_articles( $n = -1, $not = array(), $extra = array() ) {
	$e = get_category_by_slug( 'early-posts' );
	return get_posts( array_merge( array( 'numberposts' => $n, 'post__not_in' => $not, 'category__not_in' => $e ? array( $e->term_id ) : array(), 'suppress_filters' => false ), $extra ) );
}
function a7_lead_post() { $id = a7_lead_id(); if ( $id && a7_ok( $id ) ) { return $id; } $p = a7_articles( 1 ); return $p ? $p[0]->ID : 0; }
function a7_sec( $cls, $title, $note, $body, $more = '' ) {
	$id = 'h-' . sanitize_title( $title );
	return "<section class=\"band $cls\" aria-labelledby=\"$id\"><div class=\"row\"><div class=\"marg\"><h2 id=\"$id\">$title</h2>" . ( $note ? "<p>$note</p>" : '' ) . $more . "</div><div class=\"main\">$body</div></div></section>";
}
function a7_more( $url, $t ) { return '<p class="more"><a href="' . esc_url( $url ) . '">' . $t . '</a></p>'; }
/** The ledger list: date, title, topic, minutes. */
function a7_ledger( $posts, $o = array() ) {
	$h = '<ul class="ledger">';
	foreach ( $posts as $p ) { $id = is_object( $p ) ? $p->ID : $p; if ( ! a7_ok( $id ) ) { continue; } $t = a7_topic( $id );
		$h .= '<li><span class="d">' . a7_date( $id, $o['date'] ?? 'j M' ) . '</span><h3><a href="' . esc_url( get_permalink( $id ) ) . '">' . a7_title( $id ) . '</a></h3><span class="t">' . esc_html( $t['name'] ) . '</span><span class="m">' . a7_mins( $id ) . '</span></li>'; }
	return $h . '</ul>';
}
/** Registry behind the "Ledger section" block. */
function a7_sections( $tag = null, $fn = null ) { static $r = array(); if ( $tag ) { $r[ $tag ] = $fn; } return $r; }
$a7 = 'a7_sections';
add_action( 'init', function () {
	wp_register_script( 'a7-section', get_theme_file_uri( 'assets/js/section-block.js' ), array( 'wp-blocks', 'wp-element', 'wp-block-editor', 'wp-components', 'wp-server-side-render' ), '1', true );
	wp_add_inline_script( 'a7-section', 'window.a7Sections=' . wp_json_encode( array_keys( a7_sections() ) ), 'before' );
	register_block_type( 'a7/section', array(
		'api_version' => 3, 'title' => 'Ledger section', 'category' => 'theme', 'icon' => 'book-alt', 'description' => 'A finished section of the site, drawn from your published articles.',
		'attributes' => array( 'name' => array( 'type' => 'string', 'default' => 'latest' ), 'tone' => array( 'type' => 'string', 'default' => '' ), 'text' => array( 'type' => 'string', 'default' => '' ) ),
		'supports' => array( 'html' => false ), 'editor_script_handles' => array( 'a7-section' ),
		'render_callback' => function ( $a ) { $s = a7_sections(); return isset( $s[ $a['name'] ] ) ? $s[ $a['name'] ]( $a ) : ''; },
	) );
} );

/* ---------- header ---------- */
$a7( 'mark', fn() => '<a class="brand" href="' . esc_url( home_url( '/' ) ) . '" rel="home"><svg viewBox="8 12 84 76" width="38" height="34" aria-hidden="true"><path fill="currentColor" d="M8 12H60L92 88H75L52.5 31L29 88H12L36 28H8Z"/><path class="xb" d="M36 58H70V67H36Z"/></svg><span>Aadam Seventh</span></a>' );
$a7( 'tools', function () {
	return '<div class="tools"><button type="button" data-a7="search" aria-haspopup="dialog"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.500" cy="10.500" r="6.500"/><path d="M15.500 15.500L21 21"/></svg><span>Search</span></button>'
	. '<button type="button" data-a7="theme" aria-pressed="false"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="8"/><path class="f" d="M12 4a8 8 0 0 1 0 16Z"/></svg><span class="vh">Dark mode</span></button>'
	. '<a class="sub" href="' . esc_url( home_url( '/#subscribe' ) ) . '">Subscribe</a>'
	. '<button type="button" class="burger" data-a7="menu" aria-expanded="false" aria-controls="a7-menu"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 7H21M3 12H21M3 17H21"/></svg><span>Menu</span></button></div>'
	. '<dialog id="a7-search" aria-label="Search"><form role="search" method="get" action="' . esc_url( home_url( '/' ) ) . '"><label for="a7-s">Search the articles</label><div><input id="a7-s" type="search" name="s" required autocomplete="off"><button>Search</button></div></form><p>Try <a href="' . esc_url( home_url( '/?s=pension' ) ) . '">pension</a>, <a href="' . esc_url( home_url( '/?s=chitty' ) ) . '">chitty</a> or <a href="' . esc_url( home_url( '/?s=inflation' ) ) . '">inflation</a>, or <a href="' . esc_url( a7_page( 'questions' ) ) . '">start with a question</a>.</p><button type="button" class="x" data-a7="close">Close</button></dialog>';
} );
$a7( 'nav2', function () {
	$l = '';
	foreach ( array( 'questions' => 'Start with a question', 'reading-paths' => 'Reading paths', 'idea-map' => 'Idea map', 'numbers' => 'Kerala in numbers', 'try-it' => 'Interactive economics', 'saved' => 'Your reading list', 'archive' => 'Everything, by year' ) as $s => $t ) { $l .= '<li><a href="' . esc_url( a7_page( $s ) ) . '">' . $t . '</a></li>'; }
	return "<ul class=\"nav2\">$l<li><button type=\"button\" data-a7=\"surprise\">Surprise me</button></li></ul>" . '<script type="application/json" class="a7-pool">' . wp_json_encode( array_map( 'get_permalink', wp_list_pluck( a7_articles( 45 ), 'ID' ) ) ) . '</script>';
} );

/* ---------- home ---------- */
$a7( 'lead', function () {
	$id = a7_lead_post(); if ( ! $id ) { return ''; } $u = esc_url( get_permalink( $id ) ); $t = a7_topic( $id );
	return '<section class="hero" aria-labelledby="lead"><div class="pic">' . a7_img( $id, 'full', '(min-width:900px) 60vw, 100vw', true ) . '</div><div class="txt"><h1 class="vh">Aadam Seventh: economics with a Kerala lens</h1><h2 id="lead"><a href="' . $u . '">' . a7_title( $id ) . '</a></h2><p class="dek">' . a7_dek( $id ) . '</p><p class="meta"><a href="' . esc_url( $t['url'] ) . '">' . esc_html( $t['name'] ) . '</a> · ' . a7_date( $id, 'j F Y' ) . ' · ' . a7_minutes( $id ) . ' minutes</p></div></section>';
} );
$a7( 'latest', fn() => a7_sec( 'latest', 'Latest thinking', 'New articles arrive here as they are published.', a7_ledger( a7_articles( 5, array( a7_lead_post() ) ) ), a7_more( a7_page( 'archive' ), 'Everything, by year' ) ) );
$a7( 'question', function () {
	return '<section class="band ask" aria-labelledby="ask"><div class="row"><div class="marg"><h2 id="ask">The question</h2><p>Guess first, then read.</p></div><div class="main"><p class="q" id="ask-q">Anoop won ₹25 crore in the 2022 Onam bumper. How much reached his hands?</p><div class="guess" data-a7="guess" data-answer="12.9"><label for="g">Your guess, in crore rupees</label><input id="g" type="range" min="0" max="25" step="0.5" value="20"><output for="g">₹20 crore</output><button type="button">Check</button></div><div class="ans" role="status"></div><template><p><strong>About ₹12.9 crore.</strong> <span class="diff"></span> The agent’s commission came off first, then income tax. <a href="' . esc_url( get_permalink( 475 ) ) . '">Read who really pays for the lottery</a></p></template><noscript><p>About ₹12.9 crore, after commission and tax. <a href="' . esc_url( get_permalink( 475 ) ) . '">Read who really pays for the lottery</a></p></noscript></div></div></section>';
} );
$a7( 'everyday', function () {
	$h = '<section class="band daily" aria-labelledby="daily"><div class="dhead"><h2 id="daily">The economics of everyday life</h2></div><div class="dcols" aria-hidden="true"><span>What you see</span><span>What is going on</span></div><ol>';
	foreach ( a7_everyday() as $r ) { if ( ! a7_ok( $r[2] ) ) { continue; }
		$h .= '<li><a href="' . esc_url( get_permalink( $r[2] ) ) . '"><span class="see">' . esc_html( $r[0] ) . '</span><span class="is"><b>' . esc_html( $r[1] ) . '</b><small>' . a7_minutes( $r[2] ) . ' minutes</small></span><span class="im" aria-hidden="true">' . preg_replace( '/alt="[^"]*"/', 'alt=""', a7_img( $r[2], 'a7-small', '200px' ) ) . '</span></a></li>'; }
	return $h . '</ol></section>';
} );
$a7( 'kerala', function () {
	$ids = array_values( array_filter( a7_kerala_picks(), 'a7_ok' ) ); $f = array_shift( $ids );
	$b = '<article class="big"><a class="im" href="' . esc_url( get_permalink( $f ) ) . '" tabindex="-1" aria-hidden="true">' . a7_img( $f, 'full' ) . '</a><h3><a href="' . esc_url( get_permalink( $f ) ) . '">' . a7_title( $f ) . '</a></h3><p>' . a7_dek( $f ) . '</p></article><div class="rest">';
	foreach ( $ids as $id ) { $b .= '<article><a class="im" href="' . esc_url( get_permalink( $id ) ) . '" tabindex="-1" aria-hidden="true">' . a7_img( $id, 'a7-small', '(min-width:900px) 20vw, 40vw' ) . '</a><h3><a href="' . esc_url( get_permalink( $id ) ) . '">' . a7_title( $id ) . '</a></h3></article>'; }
	return a7_sec( 'kerala', 'Kerala under the lens', 'The state’s own accounts, read closely.', $b . '</div>', a7_more( get_category_link( get_category_by_slug( 'kerala' ) ), 'All Kerala articles' ) );
} );
function a7_youth_chart() {
	$rows = ''; foreach ( a7_youth() as $r ) { $rows .= "<tr><th scope=\"row\">$r[0]</th><td>" . number_format( $r[1], 1 ) . '%</td><td>' . number_format( $r[2], 1 ) . '%</td></tr>'; }
	return '<figure class="chart"><figcaption><h3>Youth unemployment in Kerala was twice India’s rate. Now it is nearly three times.</h3><p>People aged 15 to 29 in the labour force without a job, per cent</p></figcaption><div class="line" data-a7="line" data-rows="' . esc_attr( wp_json_encode( a7_youth() ) ) . '"></div><details><summary>See the figures</summary><table><thead><tr><th scope="col">Year</th><th scope="col">Kerala</th><th scope="col">India</th></tr></thead><tbody>' . $rows . '</tbody></table></details><p class="src">Source: Periodic Labour Force Survey, as compiled in <a href="' . esc_url( get_permalink( 408 ) ) . '">Educated but unemployed</a>.</p></figure>';
}
function a7_pension_chart() {
	$h = ''; foreach ( a7_pension() as $r ) { $h .= '<li><span>' . $r[0] . '</span><i style="--w:' . $r[1] . '"></i><b>₹' . number_format( $r[1], 2 ) . '</b><small>₹' . $r[2] . ' crore</small></li>'; }
	return '<figure class="chart"><figcaption><h3>Pensions take about a fifth of the state’s revenue</h3><p>Pension spending out of every ₹100 of state revenue</p></figcaption><ol class="bars">' . $h . '</ol><p class="src">2023–24 is not given in the article. Source: Kerala Budget documents via PRS, as compiled in <a href="' . esc_url( get_permalink( 435 ) ) . '">Kerala’s pension time bomb</a>.</p></figure>';
}
$a7( 'numbers', fn() => a7_sec( 'nums', 'The numbers behind the story', 'Every figure comes from an article on this site and carries its source.', a7_youth_chart(), a7_more( a7_page( 'numbers' ), 'Kerala in numbers' ) ) );
$a7( 'theory_today', function () {
	$all = array_filter( a7_theories(), fn( $t ) => a7_ok( $t[3] ) ); $k = array_keys( $all ); $d = (int) current_time( 'z' ); $c = $all[ $k[ $d % count( $k ) ] ]; $idx = array();
	$names = $all; uasort( $names, fn( $a, $b ) => strcasecmp( $a[0], $b[0] ) );
	foreach ( $names as $t ) { $idx[] = '<li><a href="' . esc_url( get_permalink( $t[3] ) ) . '">' . esc_html( $t[0] ) . '</a></li>'; }
	return a7_sec( 'theory', 'Theory library', count( $all ) . ' ideas, each explained through something ordinary. The one shown changes every day.', '<p class="term"><a href="' . esc_url( get_permalink( $c[3] ) ) . '">' . esc_html( $c[0] ) . '</a></p><p class="def">' . esc_html( $c[1] ) . '</p><ul class="terms" aria-label="All theories">' . implode( '', $idx ) . '</ul>', a7_more( a7_page( 'theory-library' ), 'Open the library' ) . a7_more( a7_page( 'idea-map' ), 'See how the ideas connect' ) );
} );
$a7( 'time', function () {
	$b = array( array( 'Under 5 minutes', 0, 4 ), array( '5 to 10', 5, 10 ), array( '11 to 15', 11, 15 ), array( 'A long evening', 16, 999 ) ); $tabs = ''; $pan = ''; $all = a7_articles( 60 );
	foreach ( $b as $i => $x ) { $l = array_slice( array_filter( $all, fn( $p ) => a7_minutes( $p->ID ) >= $x[1] && a7_minutes( $p->ID ) <= $x[2] ), 0, 4 ); if ( ! $l ) { continue; }
		$on = 2 === $i; $tabs .= "<button type=\"button\" role=\"tab\" id=\"tm$i\" aria-controls=\"tp$i\" aria-selected=\"" . ( $on ? 'true' : 'false' ) . '"' . ( $on ? '' : ' tabindex="-1"' ) . ">$x[0]</button>"; $pan .= "<div role=\"tabpanel\" id=\"tp$i\" aria-labelledby=\"tm$i\"" . ( $on ? '' : ' hidden' ) . '>' . a7_ledger( $l, array( 'date' => 'M Y' ) ) . '</div>'; }
	return a7_sec( 'time', 'How long have you got?', 'Pick by reading time.', "<div data-a7=\"tabs\"><div role=\"tablist\" aria-label=\"Reading time\">$tabs</div>$pan</div>" );
} );
function a7_path_html( $k, $p, $lv = 'h3' ) {
	$ids = array_filter( $p[2], 'a7_ok' ); $m = array_sum( array_map( 'a7_minutes', $ids ) ); $h = '';
	foreach ( $ids as $id ) { $h .= '<li data-id="' . $id . '"><a href="' . esc_url( get_permalink( $id ) ) . '">' . a7_title( $id ) . '</a> <small>' . a7_mins( $id ) . '</small></li>'; }
	return "<article class=\"path\" id=\"path-$k\"><$lv>$p[0]</$lv><p>$p[1] $m minutes in all.</p><ol>$h</ol></article>";
}
$a7( 'start', function () {
	$b = '<div class="picks">'; foreach ( array_filter( a7_selection(), 'a7_ok' ) as $id ) { $b .= '<article><h3><a href="' . esc_url( get_permalink( $id ) ) . '">' . a7_title( $id ) . '</a></h3><p>' . a7_dek( $id ) . '</p></article>'; }
	return a7_sec( 'start', 'Start here', 'Chosen by hand, not by traffic.', $b . '</div>', a7_more( a7_page( 'reading-paths' ), 'Follow a reading path' ) . a7_more( a7_page( 'questions' ), 'Start with a question' ) );
} );
function a7_signup() {
	if ( WP_Block_Type_Registry::get_instance()->is_registered( 'jetpack/subscriptions' ) ) { return do_blocks( '<!-- wp:jetpack/subscriptions {"showSubscribersTotal":false,"buttonOnNewLine":false} /-->' ); }
	return '<p class="nojp">The sign-up box appears here on WordPress.com, using the site’s own subscription service.</p>';
}
$a7( 'close', fn() => '<section class="band shut"><div class="row"><div class="marg"><h2>About the writer</h2></div><div class="main two"><div><p class="lede">Aadam Seventh is an economics researcher and educator based in Kerala, writing about the choices households face and the policies that shape them.</p>' . a7_more( a7_page( 'about-aadam-seventh' ), 'More about Aadam' ) . '</div><div id="subscribe"><h2>One idea worth thinking about.</h2><p>Independent writing on economics, society and the forces shaping everyday life.</p>' . a7_signup() . '</div></div></div></section>' );

/* ---------- article ---------- */
$a7( 'article_head', function () {
	$id = get_the_ID(); $t = a7_topic( $id ); $img = has_post_thumbnail( $id ); $mod = get_the_modified_date( 'Y-m-d', $id ) > get_the_date( 'Y-m-d', $id );
	$acts = '<div class="acts"><button type="button" data-a7="save" data-id="' . $id . '" data-title="' . esc_attr( wp_strip_all_tags( get_the_title( $id ) ) ) . '" data-url="' . esc_url( get_permalink( $id ) ) . '" aria-pressed="false">Save for later</button><button type="button" data-a7="copy" data-url="' . esc_url( get_permalink( $id ) ) . '">Copy link</button><button type="button" data-a7="share" hidden>Share</button><button type="button" data-a7="print">Print</button></div>';
	return '<header class="ahead' . ( $img ? '' : ' noimg' ) . '"' . ( a7_is_malayalam( $id ) ? ' lang="ml"' : '' ) . '><div class="row"><div class="marg"><nav aria-label="Breadcrumb"><a href="' . esc_url( home_url( '/' ) ) . '">Home</a> / <a href="' . esc_url( $t['url'] ) . '">' . esc_html( $t['name'] ) . '</a></nav></div><div class="main"><h1>' . a7_title( $id ) . '</h1></div></div>'
	. '<div class="under">' . ( $img ? '<figure class="pic">' . a7_img( $id, 'full', '(min-width:900px) 60vw, 100vw', true ) . '</figure>' : '' ) . '<div class="txt">' . ( a7_dek( $id ) ? '<p class="dek">' . a7_dek( $id ) . '</p>' : '' ) . '<p class="meta">By <a href="' . esc_url( a7_page( 'about-aadam-seventh' ) ) . '">Aadam Seventh</a><br>' . a7_date( $id, 'j F Y' ) . ( $mod ? '<br>Updated ' . get_the_modified_date( 'j F Y', $id ) : '' ) . '<br>' . a7_minutes( $id ) . ' minute read</p>' . $acts . '</div></div></header>';
} );
$a7( 'toc', function () {
	$n = 0; $li = '';
	preg_match_all( '/<h[12]\b([^>]*)>(.*?)<\/h[12]>/is', get_post_field( 'post_content', get_the_ID() ), $m, PREG_SET_ORDER );
	foreach ( $m as $x ) { $t = trim( html_entity_decode( wp_strip_all_tags( $x[2] ), ENT_QUOTES ) ); if ( '' === $t ) { continue; } $n++; $hid = preg_match( '/\bid="([^"]+)"/', $x[1], $y ) ? $y[1] : 's-' . $n; $li .= '<li><a href="#' . esc_attr( $hid ) . '">' . esc_html( $t ) . '</a></li>'; }
	$prefs = '<fieldset class="prefs" data-a7="prefs"><legend>Text size</legend><button type="button" data-size="17px">Small</button><button type="button" data-size="">Normal</button><button type="button" data-size="23px">Large</button></fieldset>';
	return '<div class="side">' . ( $n > 2 ? '<details class="toc" open><summary>In this article</summary><ol>' . $li . '</ol></details>' : '' ) . $prefs . '</div>';
} );
$a7( 'article_foot', function () {
	$id = get_the_ID(); $t = a7_topic( $id ); $c = get_category_by_slug( $t['slug'] );
	$rel = $c ? a7_articles( 3, array( $id ), array( 'category' => $c->term_id ) ) : array(); $prev = get_previous_post(); $next = get_next_post(); $th = '';
	foreach ( a7_theories() as $k => $x ) { if ( $x[3] === $id ) { $al = a7_theories(); foreach ( array_merge( $x[4], array_keys( array_filter( $al, fn( $y ) => in_array( $k, $y[4], true ) ) ) ) as $r ) { if ( a7_ok( $al[ $r ][3] ) ) { $th .= '<li><a href="' . esc_url( get_permalink( $al[ $r ][3] ) ) . '">' . $al[ $r ][0] . '</a><span>' . $al[ $r ][1] . '</span></li>'; } } } }
	$h = $th ? a7_sec( 'rel', 'Connected ideas', '', '<ul class="conn">' . $th . '</ul>', a7_more( a7_page( 'idea-map' ), 'See the idea map' ) ) : '';
	$h .= $rel ? a7_sec( 'rel', 'More in ' . esc_html( $t['name'] ), '', a7_ledger( $rel, array( 'date' => 'M Y' ) ) ) : '';
	$h .= '<nav class="pn" aria-label="Previous and next article">' . ( $prev && a7_topic( $prev->ID )['slug'] !== 'early-posts' ? '<a rel="prev" href="' . esc_url( get_permalink( $prev ) ) . '"><small>Older</small>' . a7_title( $prev->ID ) . '</a>' : '<span></span>' ) . ( $next ? '<a rel="next" href="' . esc_url( get_permalink( $next ) ) . '"><small>Newer</small>' . a7_title( $next->ID ) . '</a>' : '' ) . '</nav>';
	return $h;
} );

/* ---------- archives and search ---------- */
$a7( 'archive', function () {
	global $wp_query; $o = get_queried_object(); $n = $wp_query->found_posts; $posts = $wp_query->posts;
	if ( is_search() ) { $h = 'Results for “' . esc_html( get_search_query() ) . '”'; $d = $n . ( 1 === $n ? ' article' : ' articles' ); }
	elseif ( is_category() ) { $h = esc_html( $o->name ); $d = esc_html( a7_topic_text( $o->slug ) ); }
	elseif ( is_tag() ) { $h = 'Tagged “' . esc_html( $o->name ) . '”'; $d = $n . ' articles'; }
	elseif ( is_author() ) { $h = 'Written by Aadam Seventh'; $d = esc_html( get_the_author_meta( 'description', $o->ID ) ); }
	elseif ( is_date() ) { $h = esc_html( is_year() ? get_the_date( 'Y' ) : get_the_date( 'F Y' ) ); $d = $n . ' posts'; }
	else { $h = 'Articles'; $d = ''; }
	$slug = is_category() ? $o->slug : ''; $out = ''; $top = null;
	if ( $slug && 'early-posts' !== $slug && $wp_query->get( 'paged' ) < 2 ) { foreach ( $posts as $i => $p ) { if ( has_post_thumbnail( $p ) && a7_topic( $p->ID )['slug'] === $slug ) { $top = $p; unset( $posts[ $i ] ); break; } } }
	$out .= '<header class="phead t-' . esc_attr( $slug ) . '"><div class="row"><div class="marg"></div><div class="main"><h1>' . $h . '</h1><p>' . $d . '</p></div></div></header>';
	if ( $top ) { $out .= '<section class="hero sm"><div class="pic">' . a7_img( $top->ID, 'full', '(min-width:900px) 60vw, 100vw', true ) . '</div><div class="txt"><h2><a href="' . esc_url( get_permalink( $top ) ) . '">' . a7_title( $top->ID ) . '</a></h2><p class="dek">' . a7_dek( $top->ID ) . '</p><p class="meta">' . a7_date( $top->ID, 'j F Y' ) . ' · ' . a7_minutes( $top->ID ) . ' minutes</p></div></section>'; }
	if ( ! $posts && ! $top ) { return $out . a7_sec( '', 'Nothing found', '', '<p>No article matches that. Try a shorter word, or start from a question.</p>' . a7_question_list() ); }
	$by = array(); foreach ( $posts as $p ) { $by[ get_the_date( 'Y', $p ) ][] = $p; }
	foreach ( $by as $y => $l ) { $out .= a7_sec( 'yr', (string) $y, count( $l ) . ( 1 === count( $l ) ? ' article' : ' articles' ), a7_ledger( $l ) ); }
	return $out . '<div class="pager">' . paginate_links( array( 'prev_text' => 'Newer', 'next_text' => 'Older' ) ) . '</div>';
} );
$a7( 'years', function () {
	$h = ''; $by = array(); foreach ( a7_articles() as $p ) { $by[ get_the_date( 'Y', $p ) ][] = $p; }
	foreach ( $by as $y => $l ) { $h .= a7_sec( 'yr', (string) $y, count( $l ) . ' articles', a7_ledger( $l ) ); }
	$e = get_category_by_slug( 'early-posts' );
	return $h . ( $e ? a7_sec( 'yr', '2013 to 2020', $e->count . ' early posts', '<p>Short notes, reposts and general-knowledge lists from before this became an economics publication. <a href="' . esc_url( get_category_link( $e ) ) . '">Open the early posts</a></p>' ) : '' );
} );

/* ---------- pages ---------- */
$a7( 'page_head', function ( $a ) { return '<header class="phead ' . esc_attr( $a['tone'] ?? '' ) . '"><div class="row"><div class="marg"></div><div class="main"><h1>' . get_the_title() . '</h1>' . ( empty( $a['text'] ) ? '' : '<p>' . esc_html( $a['text'] ) . '</p>' ) . '</div></div></header>'; } );
$a7( 'library', function () {
	$h = '<div data-a7="filter">'; $f = a7_fields(); $btn = '<button type="button" data-f="" aria-pressed="true">All</button>'; foreach ( $f as $k => $v ) { $btn .= "<button type=\"button\" data-f=\"$k\" aria-pressed=\"false\">$v</button>"; }
	$h .= '<div class="filt"><label for="lib-q">Find an idea</label><input id="lib-q" type="search" autocomplete="off"><div role="group" aria-label="Field">' . $btn . '</div></div><p class="cnt" role="status"></p><dl class="lib">';
	$all = array_filter( a7_theories(), fn( $t ) => a7_ok( $t[3] ) ); uasort( $all, fn( $a, $b ) => strcasecmp( $a[0], $b[0] ) );
	foreach ( $all as $k => $t ) { $h .= "<div data-f=\"$t[2]\" id=\"t-$k\"><dt><a href=\"" . esc_url( get_permalink( $t[3] ) ) . '">' . esc_html( $t[0] ) . '</a></dt><dd>' . esc_html( $t[1] ) . '<small>' . $f[ $t[2] ] . ' · ' . a7_mins( $t[3] ) . '</small></dd></div>'; }
	return '<section class="band lb"><div class="wide">' . $h . '</dl></div></div></section>';
} );
$a7( 'map', function () {
	$f = a7_fields(); $n = array(); foreach ( a7_theories() as $k => $t ) { if ( a7_ok( $t[3] ) ) { $n[] = array( 'k' => $k, 't' => $t[0], 'd' => $t[1], 'f' => $t[2], 'u' => get_permalink( $t[3] ), 'r' => $t[4], 'big' => a7_minutes( $t[3] ) > 8 ); } }
	$key = ''; foreach ( $f as $k => $v ) { $key .= "<li class=\"f-$k\">$v</li>"; }
	$list = ''; $al = a7_theories(); foreach ( $n as $x ) { $r = array_map( fn( $q ) => $al[ $q ][0], array_merge( $x['r'], array_keys( array_filter( $al, fn( $y ) => in_array( $x['k'], $y[4], true ) ) ) ) ); $list .= '<li><a href="' . esc_url( $x['u'] ) . '">' . $x['t'] . '</a>' . ( $r ? ' connects to ' . implode( ', ', $r ) : '' ) . '</li>'; }
	return '<section class="band mapb"><div class="wide"><ul class="key">' . $key . '</ul><div class="map" data-a7="map" data-nodes="' . esc_attr( wp_json_encode( $n, JSON_UNESCAPED_UNICODE ) ) . '"></div><div class="mapinfo" role="status"><p>Choose an idea to see what it means and what it touches.</p></div><details><summary>The same map as a list</summary><ul class="maplist">' . $list . '</ul></details></div></section>';
} );
function a7_question_list() {
	$g = array(); foreach ( a7_questions() as $q ) { if ( a7_ok( $q[1] ) ) { $g[ $q[2] ][] = $q; } } $h = '';
	foreach ( $g as $k => $l ) { $h .= "<h2>$k</h2><ul class=\"qs\">"; foreach ( $l as $q ) { $h .= '<li><a href="' . esc_url( get_permalink( $q[1] ) ) . '">' . esc_html( $q[0] ) . '</a></li>'; } $h .= '</ul>'; }
	return $h;
}
$a7( 'questions', function () {
	$g = array(); foreach ( a7_questions() as $q ) { if ( a7_ok( $q[1] ) ) { $g[ $q[2] ][] = $q; } } $h = '';
	foreach ( $g as $k => $l ) { $b = '<ul class="qs">'; foreach ( $l as $q ) { $b .= '<li><a href="' . esc_url( get_permalink( $q[1] ) ) . '">' . esc_html( $q[0] ) . '</a></li>'; } $h .= a7_sec( 'qsec', $k, '', $b . '</ul>' ); }
	return $h;
} );
$a7( 'paths', function () { $h = ''; foreach ( a7_paths() as $k => $p ) { $h .= a7_path_html( $k, $p, 'h2' ); } return '<section class="band"><div class="wide paths" data-a7="paths">' . $h . '</div></section>'; } );
$a7( 'desk', function () {
	$c = get_category_by_slug( 'research' ); $l = a7_articles( -1, array(), array( 'category' => $c->term_id ) ); $l = array_filter( $l, fn( $p ) => a7_minutes( $p->ID ) >= 8 );
	return a7_sec( 'yr', 'Data studies', count( $l ) . ' longer pieces that work from official records and state their sources.', a7_ledger( $l, array( 'date' => 'M Y' ) ) ) . a7_sec( 'yr', 'How the work is done', '', '<p>Methods, sources and corrections are set out on one page. If a figure looks wrong, please say so.</p>' . a7_more( get_permalink( 430 ), 'Research methods and corrections' ) . a7_more( get_permalink( 428 ), 'Report an error' ) );
} );
$a7( 'numbers_page', function () {
	return '<section class="band np"><div class="wide">' . a7_youth_chart() . a7_pension_chart()
	. '<figure class="chart"><figcaption><h3>Twice as many students left in 2023 as in 2018</h3><p>Student emigrants from Kerala</p></figcaption><ol class="bars wide2" style="--max:2.5"><li><span>2018</span><i style="--w:1.29763"></i><b>1,29,763</b></li><li><span>2023</span><i style="--w:2.5"></i><b>about 2,50,000</b></li></ol><p class="src">Source: Kerala Migration Survey 2018 and 2023, as compiled in <a href="' . esc_url( get_permalink( 385 ) ) . '">Leaving to Learn</a>.</p></figure>'
	. '<figure class="chart"><figcaption><h3>Palakkad spends most on the Onam bumper</h3><p>Rupees spent on tickets per resident</p></figcaption><ol class="bars wide2" style="--max:373"><li><span>Palakkad</span><i style="--w:373"></i><b>₹373</b></li><li><span>Thrissur</span><i style="--w:170"></i><b>₹170</b></li><li><span>Thiruvananthapuram</span><i style="--w:131"></i><b>₹131</b></li><li><span>Kasaragod</span><i style="--w:104"></i><b>₹104</b></li></ol><p class="src">Four districts named in <a href="' . esc_url( get_permalink( 475 ) ) . '">Kerala spends ₹13,244 crore a year on lottery dreams</a>, which gives the sources. Tickets may be bought by people from outside the district.</p></figure></div></section>';
} );
$a7( 'tryit', function () {
	return a7_sec( 'try', 'The lemons market', 'Five cars, five honest owners, and a buyer who cannot tell them apart. This is the worked example from the article.', '<div class="lem" data-a7="lemons"><ol class="cars"></ol><p class="say" role="status"></p><div class="ctl"><button type="button" data-do="next">Buyers make an offer</button><button type="button" data-do="reset">Start again</button></div></div><noscript><p>Buyers offer ₹4.8 lakh, then ₹3.6 lakh, then ₹3 lakh, as the owners of the better cars leave.</p></noscript>', a7_more( get_permalink( 487 ), 'Read the market for lemons' ) )
	. a7_sec( 'try', 'What ₹2,000 will buy', 'A payment that never changes, in a world where prices do.', '<div class="inf" data-a7="inflate"><p class="big2"><output>₹1,155</output></p><p class="say">is what a fixed ₹2,000 would buy in 2040, in 2026 rupees.</p><label for="inf-r">Prices rise each year by <b>4%</b></label><input id="inf-r" type="range" min="0" max="10" step="0.5" value="4"><label for="inf-y">Year <b>2040</b></label><input id="inf-y" type="range" min="2026" max="2050" step="1" value="2040"></div>', a7_more( get_permalink( 435 ), 'Read who will finance retirement in 2040' ) );
} );
$a7( 'saved', fn() => a7_sec( 'yr', 'Saved', 'Kept in this browser only. Nothing is sent anywhere.', '<div data-a7="savedlist"><p>Nothing saved yet. Use “Save for later” on any article.</p></div>' ) . a7_sec( 'yr', 'Continue reading', 'Articles you started.', '<div data-a7="contlist"><p>Articles you leave part-way will wait for you here.</p></div>' ) );
$a7( 'lost', fn() => '<header class="phead"><div class="row"><div class="marg"></div><div class="main"><h1>This page is not in the books</h1><p>The address may have a typing error, or the page may have moved. Try one of these instead.</p></div></div></header>' . a7_sec( 'yr', 'Latest thinking', '', a7_ledger( a7_articles( 5 ) ), a7_more( a7_page( 'archive' ), 'Everything, by year' ) ) );
