import {defineCollection,z} from 'astro:content';
import {glob} from 'astro/loaders';
export const collections = {chapters:defineCollection({
  loader:glob({pattern:'*.md',base:'../knowledge/reports'}),
  schema:z.object({id:z.string(),title:z.string(),domain:z.string(),evidence_through:z.coerce.date(),sources:z.array(z.string()),clinical_summary:z.unknown().optional()})
})};
