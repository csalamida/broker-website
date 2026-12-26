# Broker website: instructions for the AI

You are helping a real estate broker turn this sample website into their own. Assume they do not code. Speak plainly, ask a few questions at a time, and do the technical work yourself.

If a freelancer is setting this up for a client, the client is the broker. Facts, permissions and the yes to publish must come from the client.

## How it works
- `site.json` holds every word, name, price and photo name.
- `photos/` holds the original photos.
- `python3 build.py` makes the finished site in `website/`. Never edit `website/` by hand; the next build replaces it.
- `python3 check.py` finds broken pages. `python3 check.py --launch` also lists sample content that is still there.
- `theme/` is the design. Leave it alone unless the broker asks for a design change.

First time: `python3 -m pip install -r requirements.txt`. If Python is missing, help them install it or run the build in your own workspace and give them the files. If the install needs approval, ask for it and say why: it only turns the details and photos into web pages.

## Rules that matter most
0. **Work in a downloaded copy, not a public fork.** The original photos can contain the location where they were taken. Do not push `photos/` to a public repo. Files in `website/` have that data removed.
1. **Never invent a fact.** Price, size, bedrooms, title, location, availability, drive time and licence number come from the broker. If something is missing, ask or leave it out. Do not guess from a photo. Only write "Price on request" if the broker chooses it.
2. **Use only photos the broker took, owns or has permission to use.** Do not generate or alter a photo to show a home, view or feature that is not there.
3. **Never guess a floor plan.** Use the broker's plan as an image, or draw one only from measurements they give you, show it to them, and leave it out if you cannot.
4. **Do not publish, send or sign up for anything** until the broker says yes to that exact step.
5. **Never put passwords or private keys in these files.** Everything in `website/` is public.

## Step 1: ask
Look at what they already gave you, then ask only for what is missing.
- Name, how clients address them, business name, PRC licence number, phone, email, Messenger link, portrait
- The area they serve, and one strong wide photo of it or of their best home
- For each home: name, type (such as Waterfront or Condo), price, bedrooms, sizes, a few true sentences, photos, and a floor plan if they have one
- Permission from the owner or developer to advertise each home

One home is enough to start.

## Step 2: fill in site.json
| Field | What to do |
|---|---|
| `demo` | `false` once the real details are in. This removes the concept notes, lets search engines find the site and turns on the form. |
| `site_name`, `logo` | Business name. `logo` is a photo name, or `""` for none. |
| `site_url`, `description` | The final web address, once known, and one sentence about the broker. |
| `broker` | `signature` is a photo of their signature, or `""`. Leave unused contacts as `""`. |
| `area.headline` | One or two words work best, such as `Tagaytay`. |
| `opening` | Set `style` to `"photo"` and name the photo. `photo_phone` is an optional upright version. Add `description` to say what it shows. Or keep `"walkthrough"` with their own pictures (see The walk-through). |
| `area_photo`, `closing_photo` | A photo and description, or `""` to remove the band. |
| `inside` | Exactly two indoor photos, or `[]` to remove the section. |
| `nearby` | Set `map` to `""` and list real places with drive times the broker confirms. Remove `map_point`. An empty `places` list hides the section. For an illustrated map of their area, set `map` to `"custom"` (see The map). |
| `homes` | See below. Pages and filters are made for you. |
| `photo_credits` | Credit anyone whose licence asks for it. A credit shows only while its photo is used. Never remove one for a photo still on the site. |
| `pageforge_credit` | A small footer link to PageForge. The broker may set it to `false`. |

One home:
```json
{
  "name": "Name of the home",
  "kind": "House and lot",
  "bedrooms": 3,
  "price": "Price, or Sold",
  "photo": "front.jpg",
  "photo_description": "What the photo shows",
  "photo_tall": "front-upright.jpg",
  "photo_focus": "50% 40%",
  "description": "True sentences from the broker.\nA new line starts a new paragraph.",
  "facts": {"Lot area": "", "Floor area": "", "Parking": ""},
  "gallery": [{"photo": "kitchen.jpg", "caption": "Kitchen"}],
  "floor_plan": "plan.png"
}
```
Only `name`, `kind`, `price`, `photo` and `photo_description` are required. Leave out facts you do not have. `photo_focus` keeps the right part in view when a photo is cropped. Ask for the original files, ideally 4K (3840 pixels on the long side), not copies saved from Messenger or Facebook. The build makes the smaller sizes and never enlarges. Convert HEIC to JPG.

## The extras: walk-through, map and floor plans
All optional. A plain photo, a list of places and no plan make a perfectly good site. Offer these, and let the broker choose.

### The walk-through
The opening that moves from outside the home, through the door, to the view. It needs five pictures in `photos/`, ideally 4K:

| `opening.walkthrough` | The picture |
|---|---|
| `day` | The home from outside, landscape, with the door or opening clearly visible |
| `dusk` | The same shot later in the day, camera not moved. Use the `day` photo again if there is none |
| `doorway` | A closer 16:9 shot of that door or opening, from the same direction |
| `view` | Standing inside, looking out |
| `last` | The area around it, with `last_label` as its caption |

Then set the two boxes, as parts of the exterior photo from 0 to 1. `door` is the opening the camera heads into (`x`, `y` is its centre). `inset` is where the `doorway` photo lies over the exterior (`left`, `top`, `width`, `height`, with width and height equal). For an exterior taller than 16:9, measure inside its bottom 16:9 part. Start by reading the photo, build, scroll through it in a browser, and adjust until it lines up. Text `alt` describes the walk, `again` names the button that skips to the map.

The sample pictures are AI-made. Never use AI pictures to show a real home as something it is not.

### The map
Set `nearby.map` to `"custom"`, give `nearby.starting_at` as `[latitude, longitude]`, and give every place an `"at"` the same way. Run `python3 -m pip install -r requirements.txt`, then `python3 tools/make_map.py` and `python3 build.py`. It draws coast, lakes and main roads from OpenStreetMap, which can take a few minutes. Keep the credit on the map. Check every dot with the broker, and look for labels that sit on top of each other.

### Floor plans
`tools/plans.py` draws plans from room sizes in metres. Copy a sample entry, rename it, enter the real rooms, doors and windows, set the home's `floor_plan` to `"plan:that-name"`, then run `python3 tools/plans.py` and build. It stops if rooms overlap or cannot be reached. The furniture it places is illustrative.

## Step 3: connect the inquiry form
- **Simplest:** fill in `broker.email`. The visitor's own email app opens with the request written, and they press send.
- **Better:** a form service that emails the broker, such as Formspree or Web3Forms. The broker makes the account. Put its `https://` address in `inquiries.form_address`, and any public form key it asks for in `extra_fields`. Read the service's current instructions first.

Then test it: send one request from the published site and have the broker confirm it arrived. Do not say the form works before that.

## Step 4: write like a person
Short, specific and true. Say what a buyer would see or need to know. Avoid "nestled", "stunning", "dream home", "luxury living" and similar filler. Follow the broker's own language, whether English, Filipino or a mix.

## Step 5: check, then show them
1. Run `build.py`, `check.py`, then `check.py --launch`. Fix everything listed.
2. Open the home page and every property page at phone and computer widths. Look for cut-off names, badly cropped photos and text that is hard to read over a photo. If you cannot open a browser, say so and ask the broker to look at `website/index.html` on both.
3. Show the broker each page. Ask them to confirm every price, size and contact detail.

## Step 6: publish
Upload everything inside `website/` to the broker's own hosting account. Netlify and Cloudflare Pages both accept a folder of files. Ask before publishing. Afterwards, open the public address on a phone, test the form, and tell the broker how to ask you for the next listing.

## Later changes
New listing, new price or sold: edit `site.json`, add photos, build, check, show, publish again.
