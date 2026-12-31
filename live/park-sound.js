// Convert this frame's actual cast and camera to uncropped SDK coordinates.
import { dayOf, hourOf, sunTimes } from './clock.js'
import { clamp } from './kit.js'

export function parkScene({ stage, view, all, seconds, season, moving, speed, walkers, groups, tables, cars, aspect }, follow) {
  const project = (x, y) => {
    const [u, v] = stage.whereabouts([x, y, 1])
    return { u: u / aspect, v }
  }
  const box = { x: view.x / aspect, y: view.y, w: view.w / aspect, h: view.h }
  const people = walkers.map(p => ({
    ...project(p.x, p.y), id: p.id, opacity: p.k, speed: p.v, talking: p.act?.do === 'talk',
  }))
  for (const p of groups) people.push({ ...project(p.x, p.y), id: p.id, opacity: p.k, speed: 0, talking: true })
  const diners = tables.map(({ seat, opacity }) => ({
    ...project(seat.x, seat.y), id: 'seat/' + seat.i, opacity,
  }))

  // Predict closest approach on the visible stretch, not directly under the
  // tower (outside the painting). Let the SDK fade trips at the crop edges.
  const trips = []
  const targetX = follow ? box.x + box.w / 2 : .5
  const targetY = follow ? box.y + box.h * .32 : .32
  for (const car of cars) {
    if (car.v < .5 || car.brake > .7 || car.parked) continue
    const { u, v } = project(car.x, car.y)
    const p = project(car.x + car.v * Math.cos(car.d), car.y + car.v * Math.sin(car.d))
    const du = p.u - u, dv = p.v - v
    const eta = ((targetX - u) * du * aspect ** 2 + (targetY - v) * dv) / ((du * aspect) ** 2 + dv ** 2)
    const [x, y, z] = stage.P.eye
    const range = Math.hypot(car.x - x, car.y - y, z)
    trips.push({ id: car.id, u, v, du, eta, speed: car.v, gain: clamp(85 / range, .36, 1),
      near: range < 95, heavy: car.kind === 'van' || car.kind === 'suv' })
  }
  const { rain, snow, wet, dark } = stage.D
  const hour = hourOf(all), winter = season === 'winter'
  return {
    view: box, follow, people, diners, cars: trips, seconds, moving, speed, hour,
    dateKey: dayOf(all), sunrise: hourOf(sunTimes(all).rise),
    day: 1 - dark, night: hour < 5.8 || hour > 23, winter: +winter, autumn: +(season === 'autumn'),
    rain, snow, wet, gust: .47 + .24 * Math.sin(seconds * .16) + .12 * Math.cos(seconds * .43),
    wind: Math.sin(seconds * .08),
  }
}
