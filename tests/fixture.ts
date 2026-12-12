import type { Script } from "../shared/types.js";
import { blankScene } from "../server/pipeline/script.js";

/** A hand-written script used for offline / integration testing (no LLM needed). */
export function fixtureScript(): Script {
  return {
    title: "How Litbuy works in 20 seconds",
    logline: "Kai finds a fit online and follows it all the way to his door.",
    hookArchetype: "curiosity gap",
    hookText: "Wait, it ships from China?",
    thumbnailText: "China to your door",
    cta: "Create your free Litbuy account, link in bio.",
    caption: "The whole Litbuy process, explained by cartoons.",
    hashtags: ["litbuy", "streetwear", "sneakers"],
    musicPrompt: "bouncy playful lo-fi hip hop, 100 bpm, warm bass, light percussion",
    scenes: [
      blankScene({ narration: "Wait. You can get this fit straight from China?", visual: "Kai in his LED-lit bedroom staring at a laptop", characters: ["kai"], transitionIn: "cut", cameraFx: "punch-in", emphasis: ["China"], camera: "slow push in", sfx: "record scratch" }),
      blankScene({ narration: "Yep. You find a product, drop it into Litbuy, and they buy it for you.", visual: "Kai taps a glowing shopping app on his phone", characters: ["kai"], transitionIn: "whip", brandMoment: "device-popup", emphasis: ["Litbuy"], onScreenText: "Step 1: Order", camera: "pan right" }),
      blankScene({ narration: "It lands in their warehouse, and Bo snaps QC photos so you can check it first.", visual: "Bo the robot photographs a hoodie in a giant warehouse", characters: ["bo"], transitionIn: "zoom", emphasis: ["QC"], sfx: "camera shutter click", camera: "pull out wide" }),
      blankScene({ narration: "Happy? Ship it, and it travels all the way to your door.", visual: "Parcel surfs across a cartoon ocean toward a city skyline", characters: ["parcel"], transitionIn: "circle", cameraFx: "shake", emphasis: ["door"], sfx: "cartoon whoosh" }),
      blankScene({ narration: "Want to try it yourself? Sign up for Litbuy, link in bio.", visual: "Kai opens the box on his doorstep and does a happy dance", characters: ["kai", "parcel"], transitionIn: "fade", brandMoment: "logo-reveal", emphasis: ["Litbuy"] }),
    ],
  };
}
