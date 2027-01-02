<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# Running the review app on Google Cloud

The app runs on Cloud Run and keeps its data in Firestore.
[ADR-0034](../docs/adr/0034-review-app-on-google-cloud.md) says why. Prices and commands were looked up
on 2027-01-01, and the steps up to the first answers were carried out on a real project the same day.
"Remove everything" hasn't been tried.

Keep the project's ID, the address of the app and the links out of this repository.

## What it costs

With a few speakers it should cost nothing, or a few cents a month:

| Service | Free | What the app needs |
| --- | --- | --- |
| [Cloud Run](https://cloud.google.com/run/pricing) | 2 million requests, 180,000 CPU seconds and 360,000 GiB seconds a month | it runs only while someone loads a page |
| [Firestore](https://cloud.google.com/firestore/pricing) | 50,000 reads and 20,000 writes a day, 1 GiB, for one database in each project | 2 reads and 1 write for each answer |
| [Artifact Registry](https://cloud.google.com/artifact-registry/pricing) | 0.5 GiB | about 70 MB for each deployment. Beyond that about $0.10 per GiB a month |
| [Cloud Build](https://cloud.google.com/build/pricing) | 2,500 minutes a month | a few minutes for each deployment |

Most of these are counted for the whole billing account, so other projects on it use up the same free
amounts. Three things keep a mistake or an attack from becoming expensive:

- **One copy.** `--max 1` lets Cloud Run start only one copy of the app. Google may exceed that for some
  minutes. One copy that is busy for a whole month would cost about $60, plus requests and reads.
- **A spending cap** on Cloud Run. Google pauses the app when it is reached. It works with some delay, and
  what is spent until then is charged.
- **A spending alert** for the whole project. It only sends e-mail, hours late, and stops nothing. It is
  there because the cap doesn't cover Firestore.

## Before the first deployment

You need a Google account, a billing account, [`gcloud`](https://cloud.google.com/sdk/docs/install) and
`uv`. Run everything in `review/`.

**1. Use a login of its own.** With this setting, `gcloud` and the app's commands keep their login in a
separate folder, and your other Google projects aren't touched. Set it in every terminal that you use for
the steps on this page:

```bash
export CLOUDSDK_CONFIG="$HOME/.config/gcloud-review"
export GOOGLE_CLOUD_PROJECT=<an ID of your choice that nobody else has>
export REGION=us-east1
gcloud auth login
```

**2. Make a project only for this app.** Then it can have the free database, and deleting the project
removes everything.

```bash
gcloud projects create "$GOOGLE_CLOUD_PROJECT"
gcloud config set project "$GOOGLE_CLOUD_PROJECT"
gcloud billing accounts list
gcloud billing projects link "$GOOGLE_CLOUD_PROJECT" --billing-account=<account ID from the list>
```

If the project belongs to an organization, add `--organization=<ID>` to the first command.
A new billing account takes only a few projects. If the last command fails because of a billing quota,
unlink a project that you don't need, or ask Google for more.

**3. Turn on the services.**

```bash
gcloud services enable run.googleapis.com cloudbuild.googleapis.com \
  artifactregistry.googleapis.com firestore.googleapis.com
```

**4. Set the alert and the cap** in the console, under Billing, "Budgets & alerts". Make two budgets:

- An **alert** ("Alerts only") for all services: $5 a month. It sends e-mails at 50%, 90% and 100% unless
  you change that. It covers all projects of the billing account unless you choose this one.
- A **spending cap** ("Spend cap enforcement") for this project and the service Cloud Run: $5 a month.
  A cap is always for one project, one service and one month, and its e-mails come at 50%, 80% and 100%.
  It counts use before the free amounts are taken off, and it isn't available for other services that the
  app uses. Google advises setting it slightly lower than what you are ready to pay.

To check both from the command line, look for `spendCap` with `CONFIGURED` in the output. `gcloud beta`
doesn't show the cap.

```bash
gcloud services enable billingbudgets.googleapis.com
gcloud billing budgets list --billing-account=<account ID>
```

**5. Make the database.** Its location can't be changed later.

```bash
gcloud firestore databases create --location="$REGION"
```

**6. Make two service accounts**, one for the running app and one for building it. Each gets only the
role that it needs.

```bash
gcloud iam service-accounts create review-app
gcloud iam service-accounts create review-build
gcloud projects add-iam-policy-binding "$GOOGLE_CLOUD_PROJECT" --condition=None \
  --member="serviceAccount:review-app@$GOOGLE_CLOUD_PROJECT.iam.gserviceaccount.com" \
  --role=roles/datastore.user
gcloud projects add-iam-policy-binding "$GOOGLE_CLOUD_PROJECT" --condition=None \
  --member="serviceAccount:review-build@$GOOGLE_CLOUD_PROJECT.iam.gserviceaccount.com" \
  --role=roles/run.builder
```

**7. Keep the private links out of the logs.** Cloud Run logs the address of each page that is opened,
and the address contains the link. Do this before you make the first link:

```bash
gcloud logging sinks update _Default \
  --add-exclusion='name=private-links,filter=LOG_ID("run.googleapis.com/requests")'
```

Even so, treat access to the project as access to the answers, and give it to nobody who shouldn't have
them.

## Deploy

The same commands put a new version in place. Links and answers stay. Wait a few minutes after step 6
the first time, because new roles don't work at once.

```bash
uv --directory ../tlbe run tgllfg audit questions --out ../review/questions.json
gcloud run deploy review --source . --region "$REGION" \
  --service-account "review-app@$GOOGLE_CLOUD_PROJECT.iam.gserviceaccount.com" \
  --build-service-account \
  "projects/$GOOGLE_CLOUD_PROJECT/serviceAccounts/review-build@$GOOGLE_CLOUD_PROJECT.iam.gserviceaccount.com" \
  --no-invoker-iam-check --min 0 --max 1 --memory 512Mi
```

- `--no-invoker-iam-check` lets people open the app without a Google account. The private links protect
  the pages.
- The first time, `gcloud` asks whether it may make a place for the images. Say yes.
- If nobody has used the app for a while, the first page takes some seconds.
- The app gets two addresses, and both work. The one that `gcloud` prints at the end has the project's
  number in it. The one below doesn't, so use it for the links.

Check that it runs. This prints `{"status":"ok"}`:

```bash
export REVIEW_URL="$(gcloud run services describe review --region "$REGION" --format='value(status.url)')"
curl "$REVIEW_URL/health"
```

## Links and answers

The commands from the [README](README.md) run on your own machine and use the database in the cloud. They
need a login of their own, once:

```bash
gcloud auth application-default login
export REVIEW_STORE=firestore
uv run tgllfg-review link A
```

Open the link on your phone or laptop and try it before you send it to anyone. Then check that step 7 works. This
must print nothing:

```bash
gcloud logging read 'LOG_ID("run.googleapis.com/requests")' --limit 1
```

If you tried it with a letter that a speaker will get, your answers are still there. Use a letter that
you won't give to anyone: `Z`, because `tgllfg audit answers --import` leaves that one out.

`cancel`, `status` and `export` work in the same way. Export now and then: that file is the only backup.

## If something goes wrong

- **To see the app's own messages:** `gcloud run services logs read review --region "$REGION"`
- **To take the app off the web:** `gcloud run services delete review --region "$REGION"`. Links and
  answers stay, and deploying again brings the app back.
- **To stop all costs at once:** `gcloud billing projects unlink "$GOOGLE_CLOUD_PROJECT"`. Google may
  delete the data after that, so export first.
- **If the cap has paused the app**, raise or lift the cap in "Budgets & alerts". It can take an hour
  until the app is back.

## Remove everything

1. Export the answers, and check the file.
2. Delete the project. Google keeps it for 30 days, in which `gcloud projects undelete` brings it back,
   and then deletes it for good.

   ```bash
   gcloud billing projects unlink "$GOOGLE_CLOUD_PROJECT"
   gcloud projects delete "$GOOGLE_CLOUD_PROJECT"
   ```

3. Delete the two budgets in the console. They belong to the billing account, not to the project.
4. End the logins on your machine, and delete their folder:

   ```bash
   gcloud auth application-default revoke
   gcloud auth revoke --all
   rm -r "$HOME/.config/gcloud-review"
   ```
