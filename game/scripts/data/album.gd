class_name Album
extends RefCounted
## Commemorative stamps. `secret` ones only show a hint until earned. Each pays `coins` once.

const LIST: Array[Dictionary] = [
	{"id": "first", "name": "First Flight", "text": "Throw the plane.", "coins": 20},
	{"id": "m100", "name": "Three Figures", "text": "Fly 100 m in one throw.", "coins": 60},
	{"id": "m250", "name": "Out of Sight", "text": "Fly 250 m in one throw.", "coins": 200},
	{"id": "m500", "name": "Half a Thousand", "text": "Fly 500 m in one throw.", "coins": 600},
	{"id": "m1000", "name": "The Kilometre", "text": "Fly 1,000 m in one throw.", "coins": 2000},
	{"id": "m2500", "name": "Long Haul", "text": "Fly 2,500 m in one throw.", "coins": 9000},
	{"id": "crisp", "name": "Crisp", "text": "Land a perfect release.", "coins": 40},
	{"id": "crisp3", "name": "Hat Trick", "text": "Three crisp throws in a row.", "coins": 250},
	{"id": "loop", "name": "Loop the Loop", "text": "Fly a full loop.", "coins": 300},
	{"id": "loop3", "name": "Barnstormer", "text": "Three loops in one flight.", "coins": 1500},
	{"id": "stall", "name": "Falling Leaf", "text": "Stall, then recover and fly on.", "coins": 80},
	{"id": "surf", "name": "Wind Rider", "text": "Surf a gust for four seconds.", "coins": 150},
	{"id": "surf2", "name": "Wave After Wave", "text": "Catch a second gust without landing.", "coins": 400},
	{"id": "skim", "name": "Lawn Mower", "text": "Skim the ground for three seconds.", "coins": 200},
	{"id": "streak20", "name": "Pocketful", "text": "Collect 20 coins in one streak.", "coins": 150},
	{"id": "streak60", "name": "Clean Sweep", "text": "Collect 60 coins in one streak.", "coins": 1500},
	{"id": "high60", "name": "Nosebleed", "text": "Climb above 60 m.", "coins": 400},
	{"id": "express", "name": "Express Post", "text": "Finish a world at Express class.", "coins": 1000},
	{"id": "world0", "name": "Page One", "text": "Cross Ruled Meadow.", "coins": 150},
	{"id": "world1", "name": "Signed For", "text": "Cross Cardboard Canyon.", "coins": 500},
	{"id": "world2", "name": "Stop Press", "text": "Cross Newsprint City.", "coins": 1500},
	{"id": "world3", "name": "Overseas", "text": "Cross Washi Sea.", "coins": 4000},
	{"id": "world4", "name": "As Drawn", "text": "Cross Blueprint Heights.", "coins": 9000},
	{"id": "world5", "name": "Delivered", "text": "Reach the Moon.", "coins": 20000},
	{"id": "maxed", "name": "Fully Franked", "text": "Take any upgrade to its last level.", "coins": 1500},

	{"id": "left", "name": "Return to Sender", "text": "Throw to the left.", "hint": "There is another direction.", "coins": 100, "secret": true},
	{"id": "home", "name": "Bedtime", "text": "Fly back in through the window.", "hint": "Home is behind you.", "coins": 250, "secret": true},
	{"id": "m42", "name": "The Answer", "text": "Land at exactly 42 m.", "hint": "Ask a big enough question.", "coins": 420, "secret": true},
	{"id": "m404", "name": "Distance Not Found", "text": "Land at exactly 404 m.", "hint": "Where did it go?", "coins": 4040, "secret": true},
	{"id": "round", "name": "Rounding Error", "text": "Land on an exact hundred.", "hint": "Not one metre more.", "coins": 500, "secret": true},
	{"id": "dart", "name": "Lawn Dart", "text": "Land straight down, nose first.", "hint": "There are worse ways to stop.", "coins": 80, "secret": true},
	{"id": "upside", "name": "Paper Beetle", "text": "Come to rest upside down.", "hint": "Legs in the air.", "coins": 200, "secret": true},
	{"id": "short", "name": "It Slipped", "text": "Throw it less than 5 m.", "hint": "We all have off days.", "coins": 50, "secret": true},
	{"id": "sun", "name": "Shady Character", "text": "Give the sun its glasses.", "hint": "It is awfully bright up there.", "coins": 300, "secret": true},
	{"id": "ufo", "name": "Close Encounter", "text": "Borrow a beam of light.", "hint": "The cows know something.", "coins": 300, "secret": true},
	{"id": "train", "name": "Fare Dodger", "text": "Ride the matchbox train.", "hint": "All aboard.", "coins": 700, "secret": true},
	{"id": "window", "name": "Night Shift", "text": "Fly in one window and out the other.", "hint": "Somebody is working late.", "coins": 1500, "secret": true},
	{"id": "ape", "name": "Beauty and the Beast", "text": "Buzz the big fellow on the tower.", "hint": "Do not get swatted.", "coins": 1500, "secret": true},
	{"id": "whale", "name": "Thar She Blows", "text": "Ride a whale's spout.", "hint": "Something is breathing out there.", "coins": 3500, "secret": true},
	{"id": "torii", "name": "Seven Gates", "text": "Thread all seven gates in one flight.", "hint": "They stand in a row for a reason.", "coins": 4000, "secret": true},
	{"id": "clock", "name": "Right on Time", "text": "Pass the tower as it strikes.", "hint": "It keeps your time.", "coins": 6000, "secret": true},
	{"id": "edge", "name": "Edge of the Page", "text": "Fly so high you see how it is done.", "hint": "What are the clouds hanging from?", "coins": 5000, "secret": true},
	{"id": "stars", "name": "Join the Dots", "text": "Complete a constellation.", "hint": "In order, please.", "coins": 9000, "secret": true},
	{"id": "tune", "name": "Perfect Pitch", "text": "Play the title.", "hint": "Eight letters. Eight notes.", "coins": 200, "secret": true},
	{"id": "code", "name": "Up Up Down Down", "text": "Enter the old code.", "hint": "Some of us still remember.", "coins": 300, "secret": true},
	{"id": "nap", "name": "Do Not Disturb", "text": "Let the plane fall asleep.", "hint": "Do nothing, properly.", "coins": 100, "secret": true},
	{"id": "cranes1", "name": "Paper Trail", "text": "Find a golden crane.", "hint": "Something golden is hiding.", "coins": 200, "secret": true},
	{"id": "cranes18", "name": "A Wish", "text": "Find all eighteen golden cranes.", "hint": "Keep folding.", "coins": 50000, "secret": true},
	{"id": "letter", "name": "Dear Moon", "text": "Read the whole letter.", "hint": "Pieces of it blew away.", "coins": 25000, "secret": true},
]


static func get_def(id: String) -> Dictionary:
	for a in LIST:
		if a.id == id:
			return a
	return {}
