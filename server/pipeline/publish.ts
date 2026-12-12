import type { Project } from "../../shared/types.js";
import { getBrand } from "../config.js";

export interface PublishKit {
  title: string;
  tiktok: string;
  instagram: string;
  youtube: { title: string; description: string };
  hashtags: string[];
  referralLink: string;
  pinnedComment: string;
}

/**
 * Platform-ready copy. TikTok and Instagram don't make caption links clickable, so they point
 * to the bio; YouTube Shorts descriptions carry the referral link directly.
 */
export function publishKit(p: Project): PublishKit {
  const brand = getBrand();
  const sc = p.script;
  if (!sc) throw new Error("No script yet");
  const tags = [...new Set([...sc.hashtags, brand.name.toLowerCase(), "shoppingfromchina", "streetwear"])].slice(0, 10);
  const hash = tags.map((t) => `#${t}`).join(" ");
  const link = brand.referralLink.trim();
  const cta = link ? `Sign up for ${brand.name} with the link in my bio 👆` : `Check out ${brand.name}: link in bio 👆`;
  return {
    title: sc.title,
    tiktok: `${sc.caption}\n\n${cta}\n\n${hash}`,
    instagram: `${sc.caption}\n\n${cta}\n.\n${hash}`,
    youtube: {
      title: `${sc.title} #shorts`.slice(0, 100),
      description: `${sc.caption}\n\n${link ? `👉 Create your ${brand.name} account: ${link}` : `👉 Search for ${brand.name} to create your account.`}\n\n${hash} #shorts`,
    },
    hashtags: tags,
    referralLink: link,
    pinnedComment: link ? `Here's the link to sign up for ${brand.name}: ${link}` : `Want to try ${brand.name}? Link in bio!`,
  };
}
