// Where little knots of people stop to talk: x, y, how many. Walking routes go around them.
export const KNOTS = [[-24.6, -3.2, 3], [-11.6, 21.4, 2], [-29.9, 41.6, 2], [27.2, -4.6, 2], [-6.4, -20.2, 2]]

/** doors: a step inside each, where people come out of the dark and go back into it */
export const DOORS = { farwellDoor: [-34.6, 28.9], malcomDoor: [-34.8, -9], bakery: [-34.8, -29], lanterna: [25.4, 11.5] }

// The regulars' own places. bench: the one on the open brick, kept for them. rail: the gap between La Lanterna's planters. away: past the bottom edge, toward the dog run.
export const JUNE = { table: [21.11, 8], seat: { x: 20.52, y: 8.5, d: 5.58 } }
export const BENCH = { walt: { x: -20.4, y: -12.5, d: 0 }, june: { x: -20.4, y: -11.62, d: 0 } }
export const RAIL = { walt: { x: 19.4, y: 7.55, d: 1.25 }, dog: { x: 20.02, y: 8.08, d: 1.74 }, host: { x: 19.85, y: 8.98, d: -1.9 } }
export const REG = { away: [-9, -39.6], benchW: [-19.6, -12.5], benchJ: [-19.6, -11.62], rail: [RAIL.walt.x, RAIL.walt.y], host: [RAIL.host.x, RAIL.host.y], chair: [20.05, 8] }
export const WAYS = ['malcomDoor>away', 'away>benchW', 'benchW>malcomDoor', 'away>malcomDoor', 'away>rail', 'rail>malcomDoor', 'riverEast>farwellDoor', 'farwellDoor>riverEast', 'farwellDoor>benchJ', 'benchJ>farwellDoor', 'farwellDoor>chair', 'chair>riverEast', 'lanterna>host', 'host>lanterna']
// winter: nobody eats outside
export const COLD = [...WAYS.filter((w) => !/chair|benchJ/.test(w)), 'farwellDoor>lanterna', 'lanterna>farwellDoor', 'lanterna>riverEast']
