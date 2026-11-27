# Wanda Nexus
## Launch from GitHub
1. Extract the archive. Upload its contents to the root of a GitHub repository. Include the hidden .pages.yml file. GitHub Desktop is convenient for including dotfiles. Keep the repository private if draft material needs to stay private.
2. Open https://app.pagescms.org and sign in with GitHub. Install the Pages CMS GitHub App for the new repository and open its production branch. The included configuration supplies the dashboard.
3. Under Brand, contact and site settings, enter your real email, phone, social accounts and full production domain (including https://). Email and phone become clickable on Contact. Review service coverage and local professional credentials before launching.
4. Import the repository into Netlify and select the same branch. The included netlify.toml sets the build command to python3 build.py and publish directory to dist. For Vercel, import as Other and use the included vercel.json. Check your chosen plan's business-use terms and limits.
5. Open /admin/ on your domain to return to Pages CMS. Saving a change commits to the selected branch. Your connected host builds and publishes the update. Check its deploy log if an edit does not appear.
## Everyday editing
- Pages controls Home, Services, Journal, About and Contact. Add an article-layout page for a new topic. The home slug maps to the root address. Keep a published page with this slug for a working landing page.
- Use Services for individual offerings. Matching Category values group related services together. Blog posts appear in Journal. Order controls sorting, lowest first.
- Published controls the public route. Menu independently controls header navigation. The contact button is managed under site settings. Use internal paths with leading and trailing slashes, such as /contact/. Update manually entered links if you rename a slug.
- Use blank lines for paragraphs. Add or reorder content sections with headings, images, alt text and links. The homepage has separate switches for featured services and posts. Lower Order values appear first.
- Upload artwork through image fields. Hero and blog images use fixed frames that crop to fit. Keep important subjects near the centre. Brand artwork fits inside its frame. Social entries accept an uploaded icon, accessible label and link.
- Edit each entry's search title, description and optional full canonical URL. Noindex excludes an entry from the generated sitemap. Check /sitemap.xml and /robots.txt after publishing. The domain setting overrides the host-provided address.
- To undo an accidental edit, restore the previous commit in GitHub and redeploy.
## Local preview
From this folder run python3 build.py followed by python3 -m http.server 8000 --directory dist. Open http://localhost:8000. The build uses the Python standard library. Content, settings and images live in this repository. Dashboard authentication is hosted by Pages CMS.
