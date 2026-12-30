<?php
/**
 * Editorial data for the curated parts of the site.
 * Everything here is plain text you can edit. IDs are WordPress post IDs.
 */
if ( ! defined( 'ABSPATH' ) ) { exit; }

/** Lead story. Set 0 to always use the newest curated article. */
function a7_lead_id() { return (int) apply_filters( 'a7_lead_id', (int) get_option( 'a7_lead_id', 0 ) ); }

/** Editor's selection: chosen by hand, never by traffic. */
function a7_selection() { return array( 446, 461, 456 ); }

/** The ordinary thing on the left, its economics on the right. */
function a7_everyday() {
	return array(
		array( 'A used car', 'The market for lemons', 487 ),
		array( 'A lottery ticket', 'A tax on hope', 475 ),
		array( 'A savings account', 'Financial repression', 482 ),
		array( 'A teacher’s pay rise', 'Baumol’s cost disease', 446 ),
		array( 'A plot with twelve owners', 'The anticommons', 469 ),
		array( 'A monthly chitty', 'Trust as finance', 451 ),
		array( 'A hotter April', 'Shifting baselines', 456 ),
		array( 'A smaller biscuit packet', 'Shrinkflation', 296 ),
	);
}

/** Kerala section: first item is the large one. */
function a7_kerala_picks() { return array( 435, 451, 385, 404, 416 ); }

/** term, one-line meaning, field, post ID, related keys */
function a7_theories() {
	return array(
		'lemons'       => array( 'Market for lemons', 'When buyers cannot tell good from bad, they pay a middling price, and the good sellers leave.', 'markets', 487, array( 'game', 'decoy', 'rosca' ) ),
		'shrinkflation'=> array( 'Shrinkflation', 'The price stays the same and the packet gets smaller.', 'markets', 296, array( 'illusion', 'decoy' ) ),
		'decoy'        => array( 'Decoy pricing', 'A third option nobody is meant to buy, placed there to make another one look sensible.', 'markets', 23, array( 'sunk' ) ),
		'shadow'       => array( 'Shadow economy', 'Work and trade that never appear in the official accounts.', 'markets', 308, array( 'crony', 'cobra' ) ),
		'digital'      => array( 'Digital colonialism', 'Power that comes from owning the platforms and the data other countries depend on.', 'markets', 302, array( 'drain', 'neolib' ) ),
		'windfall'     => array( 'Windfall gains', 'Money that arrives without work is often spent by different rules from money that was earned.', 'behaviour', 484, array( 'illusion', 'dutch', 'lottery' ) ),
		'sunk'         => array( 'Sunk cost fallacy', 'Carrying on because of what is already spent, not because of what lies ahead.', 'behaviour', 34, array( 'helpless' ) ),
		'helpless'     => array( 'Learned helplessness', 'After enough failures outside our control, we stop trying even when trying would work.', 'behaviour', 264, array( 'baseline' ) ),
		'baseline'     => array( 'Shifting baselines', 'Each generation takes the world it was born into as normal, so slow losses go unnoticed.', 'behaviour', 456, array( 'doughnut' ) ),
		'prisoner'     => array( 'Prisoner’s dilemma', 'Two people each make the sensible choice for themselves, and both end up worse off.', 'behaviour', 48, array( 'game', 'anticommons' ) ),
		'game'         => array( 'Game theory', 'The study of choices where the result depends on what others choose too.', 'behaviour', 331, array() ),
		'repression'   => array( 'Financial repression', 'Rules that hold interest below inflation, so savers quietly help pay the government’s debt.', 'money', 482, array( 'illusion', 'liquidity', 'goldstd' ) ),
		'illusion'     => array( 'Money illusion', 'Judging by the number on the note and forgetting what it buys.', 'money', 288, array() ),
		'liquidity'    => array( 'Liquidity trap', 'Interest rates fall as far as they can go, and people still hold on to their cash.', 'money', 294, array( 'multiplier', 'stagflation' ) ),
		'stagflation'  => array( 'Stagflation', 'Prices rise while jobs and output stall.', 'money', 40, array() ),
		'goldstd'      => array( 'Gold standard', 'A system in which paper money could be exchanged for a fixed weight of gold.', 'money', 24, array() ),
		'multiplier'   => array( 'Multiplier effect', 'One rupee of spending becomes someone’s income, part of which is spent again.', 'money', 333, array( 'dutch' ) ),
		'cobra'        => array( 'Cobra effect', 'A reward meant to solve a problem gives people a reason to make more of it.', 'state', 473, array( 'lottery', 'prisoner' ) ),
		'baumol'       => array( 'Baumol’s cost disease', 'Wages rise in slow-changing work like teaching because they must keep up with everywhere else.', 'state', 446, array( 'multiplier' ) ),
		'lottery'      => array( 'Regressive tax', 'A tax that takes a larger share from those who have less.', 'state', 475, array() ),
		'crony'        => array( 'Crony capitalism', 'Profit that depends on friends in office more than on customers.', 'state', 29, array( 'neolib' ) ),
		'neolib'       => array( 'Neoliberalism', 'The belief that markets should do more and the state should do less.', 'state', 27, array() ),
		'anticommons'  => array( 'Tragedy of the anticommons', 'When too many owners can each say no, a useful thing goes unused.', 'commons', 469, array( 'rosca' ) ),
		'rosca'        => array( 'Rotating savings (chitty)', 'A group pays in every month and one member takes the pot each time.', 'commons', 451, array( 'repression' ) ),
		'dutch'        => array( 'Dutch disease', 'A flood of money from one source makes everything else the economy produces harder to sell.', 'commons', 292, array( 'drain' ) ),
		'kuznets'      => array( 'Kuznets curve', 'The idea that inequality first rises and then falls as a country grows richer.', 'commons', 309, array( 'doughnut' ) ),
		'doughnut'     => array( 'Doughnut economics', 'Meet everyone’s needs without overshooting what the planet can bear.', 'commons', 10, array() ),
		'drain'        => array( 'Drain of wealth', 'The argument that colonial rule moved India’s wealth to Britain without return.', 'commons', 35, array( 'crony' ) ),
	);
}
function a7_fields() {
	return array( 'markets' => 'Buying and selling', 'behaviour' => 'How people decide', 'money' => 'Money and prices', 'state' => 'State and policy', 'commons' => 'Land, wealth and growth' );
}

/** question, post ID, group */
function a7_questions() {
	return array(
		array( 'Why does an honest car seller get a bad price?', 487, 'At home' ),
		array( 'What does my savings account really earn?', 482, 'At home' ),
		array( 'Who gets the chitty money first, and who carries the risk?', 451, 'At home' ),
		array( 'Why is money I didn’t earn so hard to keep?', 484, 'At home' ),
		array( 'Why is my packet of biscuits smaller?', 296, 'At home' ),
		array( 'Who really pays for the lottery?', 475, 'In Kerala' ),
		array( 'Why does one empty plot stay empty for twenty years?', 469, 'In Kerala' ),
		array( 'Why can’t graduates find work here?', 408, 'In Kerala' ),
		array( 'Who will pay my pension in 2040?', 435, 'In Kerala' ),
		array( 'Where does the liquor money go?', 461, 'In Kerala' ),
		array( 'Can my roof power the state?', 404, 'In Kerala' ),
		array( 'Why do teachers’ salaries rise if teaching hasn’t changed?', 446, 'In government' ),
		array( 'Why do good rules make problems worse?', 473, 'In government' ),
		array( 'Should fewer people mean fewer seats in Parliament?', 352, 'In government' ),
		array( 'Is Kerala’s debt its own fault?', 391, 'In government' ),
		array( 'Has it always been this hot?', 456, 'In government' ),
	);
}

/** key => title, purpose, post IDs in reading order */
function a7_paths() {
	return array(
		'first' => array( 'New to economics', 'Four ideas you already live with.', array( 34, 487, 473, 446 ) ),
		'purse' => array( 'Your household money', 'Savings, chitties, luck and the shrinking rupee.', array( 288, 482, 451, 484, 475 ) ),
		'state' => array( 'How Kerala pays its way', 'Debt, drink, pensions and what is left over.', array( 391, 461, 435, 424 ) ),
		'leave' => array( 'Why the young leave', 'From an empty classroom to a full flight.', array( 362, 408, 385, 323 ) ),
	);
}

/** Figures below are taken from the linked articles, which list the original sources. */
function a7_youth() {
	return array(
		array( '2017–18', 36.3, 17.8 ), array( '2018–19', 35.2, 17.3 ), array( '2019–20', 35.4, 15.0 ), array( '2020–21', 33.7, 12.9 ),
		array( '2021–22', 30.9, 12.4 ), array( '2022–23', 28.7, 10.0 ), array( '2023–24', 29.9, 10.2 ),
	);
}
function a7_pension() {
	return array( array( '2020–21', 18.32, '18,943' ), array( '2021–22', 23.06, '26,899' ), array( '2022–23', 19.66, '26,090' ), array( '2024–25', 22.32, '27,875' ), array( '2025–26 (revised)', 21.46, '29,415' ), array( '2026–27 (budget)', 20.89, '35,439' ) );
}
