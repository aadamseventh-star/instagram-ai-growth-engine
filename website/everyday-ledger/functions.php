<?php
/** Everyday Ledger: theme set-up. */
if ( ! defined( 'ABSPATH' ) ) { exit; }
require __DIR__ . '/inc/library.php';
require __DIR__ . '/inc/content.php';
require __DIR__ . '/inc/render.php';

add_action( 'after_setup_theme', function () {
	add_theme_support( 'post-thumbnails' );
	add_theme_support( 'responsive-embeds' );
	add_theme_support( 'editor-styles' );
	add_editor_style( 'assets/css/ledger.css' );
	add_image_size( 'a7-wide', 1200, 0 );
	add_image_size( 'a7-small', 480, 0 );
} );

add_action( 'wp_enqueue_scripts', function () {
	$v = wp_get_theme()->get( 'Version' );
	wp_enqueue_style( 'a7', get_theme_file_uri( 'assets/css/ledger.css' ), array(), $v );
	wp_enqueue_script( 'a7', get_theme_file_uri( 'assets/js/ledger.js' ), array(), $v, array( 'strategy' => 'defer', 'in_footer' => true ) );
} );

/* Set the saved colour mode before first paint, and preload the two fonts used above the fold. */
add_action( 'wp_head', function () {
	echo '<script>try{var p=JSON.parse(localStorage.a7||"{}");if(p.theme)document.documentElement.dataset.theme=p.theme;if(p.size)document.documentElement.style.setProperty("--read",p.size)}catch(e){}</script>';
	foreach ( array( 'newsreader-display', 'newsreader-text' ) as $f ) {
		printf( '<link rel="preload" as="font" type="font/woff2" crossorigin href="%s">', esc_url( get_theme_file_uri( "assets/fonts/$f.woff2" ) ) );
	}
}, 1 );

/*
 * Search descriptions. WordPress.com prints its own description, canonical, Open Graph and
 * Organization/WebSite data, so nothing is added there. Elsewhere, fill the gaps.
 */
add_action( 'wp_head', function () {
	if ( defined( 'IS_WPCOM' ) || defined( 'JETPACK__VERSION' ) || defined( 'WPSEO_VERSION' ) ) { return; }
	$d = is_singular() ? ( a7_page_text( get_post_field( 'post_name', get_queried_object_id() ) ) ?: get_the_excerpt() ) : ( is_category() ? a7_topic_text( get_queried_object()->slug ) : get_bloginfo( 'description' ) . '. Independent writing on economics, society and the forces shaping everyday life in Kerala.' );
	if ( $d ) { printf( '<meta name="description" content="%s">', esc_attr( wp_strip_all_tags( $d ) ) ); }
	if ( is_front_page() ) { printf( '<link rel="canonical" href="%s">', esc_url( home_url( '/' ) ) ); }
}, 2 );

/* Article and breadcrumb data: these are not printed by WordPress.com. */
add_action( 'wp_head', function () {
	if ( ! is_singular( 'post' ) ) { return; }
	$id = get_queried_object_id(); $t = a7_topic( $id );
	$g = array(
		array_filter( array( '@type' => 'Article', 'headline' => get_the_title( $id ), 'description' => get_the_excerpt( $id ), 'datePublished' => get_the_date( 'c', $id ), 'dateModified' => get_the_modified_date( 'c', $id ), 'mainEntityOfPage' => get_permalink( $id ), 'image' => get_the_post_thumbnail_url( $id, 'full' ) ?: null, 'inLanguage' => a7_is_malayalam( $id ) ? 'ml' : 'en-IN',
			'author' => array( '@type' => 'Person', 'name' => 'Aadam Seventh', 'url' => home_url( '/about-aadam-seventh/' ), 'sameAs' => array( 'https://www.linkedin.com/in/aadam-seventh-02a506106/' ) ) ) ),
		array( '@type' => 'BreadcrumbList', 'itemListElement' => array(
			array( '@type' => 'ListItem', 'position' => 1, 'name' => 'Home', 'item' => home_url( '/' ) ),
			array( '@type' => 'ListItem', 'position' => 2, 'name' => $t['name'], 'item' => $t['url'] ),
			array( '@type' => 'ListItem', 'position' => 3, 'name' => get_the_title( $id ) ) ) ),
	);
	echo '<script type="application/ld+json">' . wp_json_encode( array( '@context' => 'https://schema.org', '@graph' => $g ), JSON_UNESCAPED_UNICODE | JSON_HEX_TAG ) . '</script>';
} );

/* Topic pages leave out the 2013–2020 imports; their URLs and their own archive still work. */
add_action( 'pre_get_posts', function ( $q ) {
	if ( is_admin() || ! $q->is_main_query() ) { return; }
	if ( $q->is_category() ) { $q->set( 'posts_per_page', 40 ); }
} );
add_action( 'init', function () {
	register_block_pattern_category( 'a7', array( 'label' => 'Everyday Ledger: article starts' ) );
	register_block_pattern_category( 'a7-parts', array( 'label' => 'Everyday Ledger: article pieces' ) );
	foreach ( array( 'ledger-note' => 'Margin note', 'ledger-key' => 'Key figure' ) as $s => $l ) { register_block_style( 'core/paragraph', array( 'name' => $s, 'label' => $l ) ); }
	register_block_style( 'core/group', array( 'name' => 'ledger-summary', 'label' => 'In brief' ) );
	register_block_style( 'core/table', array( 'name' => 'ledger', 'label' => 'Ledger' ) );
} );

/** One-line search descriptions for the feature pages, which have no body text of their own. */
function a7_page_text( $slug ) {
	$t = array(
		'theory-library' => 'Economic theories explained through ordinary things: a used car, a lottery ticket, a biscuit packet. Browse the library by subject.',
		'research-desk'  => 'Longer studies of the Kerala and Indian economy by Aadam Seventh, with sources and calculation notes.',
		'idea-map'       => 'A map of the economic theories on this site and how each one connects to the others, with a plain list version.',
		'questions'      => 'Start with a question about money, work or policy and follow it to the article that answers it.',
		'reading-paths'  => 'Short sequences of articles that build one economic subject step by step.',
		'numbers'        => 'Charts drawn from the published articles, each with its source and a table of the figures.',
		'try-it'         => 'Small interactive explainers: watch a used-car market unravel, and see what inflation does to a fixed pension.',
		'saved'          => 'The articles you saved or left part-read, stored only in this browser.',
		'archive'        => 'Every article by Aadam Seventh, listed by year.',
	);
	return isset( $t[ $slug ] ) ? $t[ $slug ] : '';
}
