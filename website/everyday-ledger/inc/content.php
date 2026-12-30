<?php
/**
 * Presentation of existing article HTML.
 * Nothing here changes what is stored: it tidies the output as the page is drawn.
 */
if ( ! defined( 'ABSPATH' ) ) { exit; }

function a7_is_malayalam( $id ) { return (bool) preg_match( '/[\x{0D00}-\x{0D7F}]{3}/u', get_post_field( 'post_title', $id ) . mb_substr( wp_strip_all_tags( get_post_field( 'post_content', $id ) ), 0, 400 ) ); }

function a7_minutes( $id ) {
	static $c = array();
	return $c[ $id ] ??= max( 1, (int) round( count( preg_split( '/\s+/u', trim( wp_strip_all_tags( get_post_field( 'post_content', $id ) ) ) ) ) / 220 ) );
}

/** Decide what each inline-styled element is, keep chart marks intact, and drop the rest of the decoration. */
function a7_tidy_styles( $html ) {
	$p = new WP_HTML_Tag_Processor( $html );
	while ( $p->next_tag() ) {
		$s = $p->get_attribute( 'style' );
		if ( ! is_string( $s ) || '' === $s ) { continue; }
		$r = array();
		foreach ( explode( ';', $s ) as $d ) { $x = explode( ':', $d, 2 ); if ( 2 === count( $x ) ) { $r[ strtolower( trim( $x[0] ) ) ] = trim( $x[1] ); } }
		$bg = $r['background'] ?? $r['background-color'] ?? '';
		$tag = $p->get_tag();
		if ( isset( $r['height'] ) && in_array( $tag, array( 'DIV', 'SPAN' ), true ) ) { // A bar, dot or swatch in a chart.
			unset( $r['border-radius'], $r['box-shadow'] );
			if ( $bg ) { $p->add_class( 'a7-mark' ); }
		} else {
			$size = isset( $r['font-size'] ) ? (float) $r['font-size'] : 0;
			if ( str_contains( $s, 'rem' ) || str_contains( $s, 'em' ) ) { $size = $size && $size < 6 ? $size * 16 : $size; }
			if ( str_contains( $bg, 'gradient' ) ) { $p->add_class( 'a7-lead' ); }
			elseif ( $bg && in_array( $tag, array( 'DIV', 'P', 'FIGURE', 'SECTION' ), true ) && ! str_contains( $bg, 'rgba(255,255,255' ) && ! in_array( strtolower( $bg ), array( '#fff', '#ffffff', 'white', 'transparent' ), true ) ) { $p->add_class( 'a7-panel' ); }
			if ( $size >= 28 ) { $p->add_class( 'a7-big' ); } elseif ( $size >= 21 ) { $p->add_class( 'a7-mid' ); } elseif ( $size && $size <= 13.5 ) { $p->add_class( 'a7-small' ); }
			foreach ( array_keys( $r ) as $k ) {
				if ( preg_match( '/^(background|color|border|box-shadow|font-family|font-size|letter-spacing|line-height|text-shadow|padding|max-width|min-height)/', $k ) ) { unset( $r[ $k ] ); }
			}
			if ( isset( $r['font-weight'] ) && (int) $r['font-weight'] > 700 ) { $r['font-weight'] = '600'; }
		}
		$o = ''; foreach ( $r as $k => $v ) { $o .= "$k:$v;"; }
		$o ? $p->set_attribute( 'style', $o ) : $p->remove_attribute( 'style' );
	}
	return $p->get_updated_html();
}

function a7_headings( $set = null ) { static $h = array(); if ( is_array( $set ) ) { $h = $set; } return $h; }

add_filter( 'the_content', function ( $html ) {
	if ( is_admin() || ! is_singular() || ! in_the_loop() ) { return $html; }
	$id = get_the_ID();
	$html = a7_tidy_styles( $html );
	/* One H1 per page: headings typed as H1 inside an article are shown as H2. */
	$html = preg_replace( array( '/<h1(\s|>)/i', '/<\/h1>/i' ), array( '<h2$1', '</h2>' ), $html );
	/* Do not show the cover picture twice. */
	$thumb = get_the_post_thumbnail_url( $id, 'full' );
	if ( $thumb && preg_match( '/^\s*<figure\b.*?<\/figure>/is', $html, $m ) && str_contains( $m[0], pathinfo( $thumb, PATHINFO_FILENAME ) ) ) { $html = substr( $html, strlen( $m[0] ) ); }
	/* Wide tables scroll inside their own box. */
	$html = preg_replace( '/<figure([^>]*wp-block-table[^>]*)>\s*<table/i', '<figure$1 tabindex="0" role="group" aria-label="Table"><a7table', $html );
	$html = preg_replace( '/<table\b.*?<\/table>/is', '<div class="a7-scroll" tabindex="0" role="group" aria-label="Table">$0</div>', $html );
	$html = str_replace( '<a7table', '<table', $html );
	/* Section list. */
	$list = array(); $n = 0;
	$html = preg_replace_callback( '/<h2\b([^>]*)>(.*?)<\/h2>/is', function ( $m ) use ( &$list, &$n ) {
		$t = trim( html_entity_decode( wp_strip_all_tags( $m[2] ), ENT_QUOTES ) ); if ( '' === $t ) { return ''; }
		$n++; $hid = preg_match( '/\bid="([^"]+)"/', $m[1], $x ) ? $x[1] : 's-' . $n;
		$list[] = array( $hid, $t );
		return '<h2' . ( empty( $x ) ? ' id="' . $hid . '"' : '' ) . $m[1] . '>' . $m[2] . '</h2>';
	}, $html );
	a7_headings( $list );
	return $html;
}, 20 );
