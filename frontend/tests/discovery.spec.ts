import {test,expect} from "@playwright/test";
import {randomUUID} from "node:crypto";

test("register, discover, approve, preserve versions and sign out",async({page},testInfo)=>{
  await page.goto("/");
  await page.getByRole("link",{name:"Create your workspace"}).click();
  await page.getByRole("link",{name:"Register",exact:true}).click();
  await page.locator('[name="firstName"]').fill("Phase");
  await page.locator('[name="lastName"]').fill("Zero");
  await page.locator('[name="email"]').fill("phase0-"+randomUUID()+"@example.test");
  await page.locator('[name="password"]').fill("Axion-browser-proof-2026!");
  await page.locator('[name="password-confirm"]').fill("Axion-browser-proof-2026!");
  await page.getByRole("button",{name:"Register",exact:true}).click();
  await expect(page.getByRole("heading",{name:"Create your workspace"})).toBeVisible();
  const cookies=await page.context().cookies();
  expect(cookies.find(cookie=>cookie.name==="axion_session")?.httpOnly).toBe(true);
  const origin={Origin:"http://localhost:3000"};
  expect((await page.request.post("/api/tenants",{data:{name:"Rejected origin"},headers:{Origin:"http://untrusted.test"}})).status()).toBe(403);
  await page.getByRole("button",{name:"Try a demo company"}).click();
  await expect(page.getByRole("heading",{name:"Workspace overview"})).toBeVisible();
  const tenants=await (await page.request.get("/api/tenants")).json();
  const demo=tenants[0],base="/api/tenants/"+demo.id;
  const report=await (await page.request.get(base+"/discovery-report")).json();
  expect(report.counts.employees).toBe(100);
  expect(report.employee_status.active).toBe(90);
  const errors:string[]=[];
  page.on("pageerror",error=>errors.push(error.message));
  await page.goto("/workspace/dep");
  await page.getByRole("button",{name:"Generate DEP",exact:true}).click();
  await expect(page.getByRole("heading",{name:"Version 1",exact:true})).toBeVisible();
  await page.getByLabel("Review reason").fill("Reviewed synthetic inventory; unknown facts remain documented.");
  await page.getByRole("button",{name:"Save profile decision"}).click();
  await expect(page.locator("tbody .pill").first()).toHaveText("approved");
  const exportUrl=await page.getByRole("link",{name:"Export JSON"}).getAttribute("href");
  const first=await (await page.request.get(exportUrl!)).json();
  expect(first.version_number).toBe(1);
  expect(first.profile_snapshot.schema_version).toBe(1);
  const created=await page.request.post(base+"/organizations",{headers:origin,data:{name:"Added after snapshot"}});
  expect(created.status()).toBe(201);
  await page.getByRole("button",{name:"Generate DEP",exact:true}).click();
  await expect(page.getByRole("heading",{name:"Version 2",exact:true})).toBeVisible();
  const preserved=await (await page.request.get(exportUrl!)).json();
  expect(preserved.profile_snapshot).toEqual(first.profile_snapshot);
  if(process.platform!=="win32"){
    const pdfUrl=await page.getByRole("link",{name:"Export PDF"}).getAttribute("href");
    const pdf=await page.request.get(pdfUrl!);expect(pdf.status()).toBe(200);expect((await pdf.body()).subarray(0,5).toString()).toBe("%PDF-");
  }
  const company=await (await page.request.post("/api/tenants",{headers:origin,data:{name:"Browser proof company"}})).json();
  await page.reload();
  await page.getByLabel("Select company workspace").selectOption(company.id);
  await page.goto("/workspace");
  await expect(page.getByText("Start your company discovery",{exact:true})).toBeVisible();
  await page.getByLabel("Select company workspace").selectOption(demo.id);
  for(const width of [1440,768,390]){
    await page.setViewportSize({width,height:960});
    await page.screenshot({path:testInfo.outputPath("overview-"+width+".png"),fullPage:true});
    expect(await page.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth)).toBe(true);
  }
  expect(errors).toEqual([]);
  if(await page.getByRole("button",{name:"Open navigation",exact:true}).isVisible())await page.getByRole("button",{name:"Open navigation",exact:true}).click();
  await page.getByRole("button",{name:"Sign out",exact:true}).click();
  const confirm=page.getByRole("button",{name:"Logout",exact:true});
  await expect(confirm).toBeVisible();
  await confirm.click();
  await expect(page.getByRole("heading",{name:"Know your company."})).toBeVisible();
  expect((await page.request.get("/api/tenants")).status()).toBe(401);
});
