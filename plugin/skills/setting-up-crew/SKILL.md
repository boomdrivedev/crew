---
name: setting-up-crew
description: Set crew up on an Apple silicon Mac from the quick start's one line or the cloud's first run's line, and keep that Mac's flake after. It installs Nix, attaches the Mac to the person's Boomdrive Cloud account with the line's code as soon as flume is installed, runs each of the account's drives the person picks, taking each drive and the repository its agents work in from the account, starts the Mac's own nix-darwin flake from crew's template at crew's stable, fills in the person's choices, makes the state repository, switches the Mac to the flake, and makes each drive's state and starts each drive's agents. Use when a person asks to set up crew or Boomdrive on their Mac, gives the quick start's line, or, on a Mac this skill set up, asks to add or remove a drive, add or remove a repository, move a drive's main level to another repository, change a role's Claude account or the review links' host, give sluice the Mac's signing key, take a new release of crew, or undo such a change.
---

# Setting up crew on a Mac

You set this Mac up to run one or more drives of crew's: each drive's agents in herdr, in a herdr session of the drive's own, each drive's plan in a state repository on GitHub, and everything installed by the Mac's own flake. You do the work. Take the steps in order. Each step first reads what already stands and skips what it would make, so running this again changes nothing. Where you cannot read something a step depends on, stop and tell the person what you could not read.

## What you ask the person

Ask only for these, each as one action, and do everything else yourself:

- **Their Mac password**, for each command that runs as root: the install, each switch, and moving a file under `/etc`. It is typed in macOS's own dialog (see The password, below), never to you.
- **Their sign-ins**: the cloud's MCP server (step 3), only on an attached Mac where a drive picked has no repository; GitHub (step 5); Pending You and Claude Code (step 11).
  - Where your session has not loaded the cloud's MCP server once it is added, a restart of the session that keeps its conversation (step 3).
- **A payment**: a Claude plan, where Claude Code is not signed in and they have none.
- **A new attach code**, only where the cloud refuses the line's (step 3): the page's `New code` gives one.
- **Which drives the Mac runs**, only where the account holds several (step 3).
- **Their choices**:
  - At step 3, only on an attached Mac where a drive picked has no repository: which of the repositories the Boomdrive App reaches to add to that drive.
  - At step 6: the repositories and the drive's name, only on a Mac with no attach (on an attached Mac both come from its account); which repository a drive's agents work in, only on an attached Mac where the cloud registers several to that drive and the person picked none of them at step 3; the state repository; and the host the review links open on.

Ask for no name that only crew's own form needs. You name their Claude sign-in yourself and, where its own name is not one crew accepts, the Mac, and tell the person both names in the message of choices (step 6).

## 1. The Mac

```sh
uname -sm
```

It must print `Darwin arm64`. Otherwise stop: this skill sets up an Apple silicon Mac, and nixpkgs builds nothing for an Intel Mac. A NixOS machine or another Linux host is not set up by this skill.

Then read whether the Mac runs nix-darwin already: `/run/current-system/darwin-version` stands where it does. If it does, follow A Mac with its own nix-darwin flake, below, in place of steps 2, 4 and 10.

## 2. Nix and the set

Where `/nix/var/nix/profiles/default/bin/nix` stands and `nix config show` holds `boomdrive.cachix.org` in `substituters` or `extra-substituters`, skip this step.

Tell the person in two lines what the install does: it installs Nix where the Mac has none, trusts the family's cache, and adds Boomdrive's tools to their profile for the first switch, which step 10 takes out again. Then run Boomdrive's one install, with the password helper:

```sh
SUDO_ASKPASS="$askpass" DISPLAY=:0 \
  sh -c "$(curl -fsSL https://github.com/boomdrivedev/boomdrive/releases/latest/download/install.sh)" install --yes
```

Your shell does not read Nix's profile on its own until a new session. Until the switch, start each command that runs `nix` with:

```sh
. /nix/var/nix/profiles/default/etc/profile.d/nix-daemon.sh
```

## 3. The account

Where the line the person gave carries `flume host attach --cloud <address> <code>`, attach this Mac to their Boomdrive Cloud account now, before the flake's long first switch: the code lapses ten minutes after the page made it. Where the line carries none, skip this step: the Mac is set up with one drive and no attach, and step 6 asks for the drive's repositories and name; a second drive is added later (Keeping the flake).

Where an account's `host.toml` already stands in flume's accounts folder, `${XDG_CONFIG_HOME:-$HOME/.config}/flume/accounts/<account>/host.toml`, with the line's address as its `cloud_origin`, the Mac is attached already: skip the attach, and read the drives from that file's `[[drives]]`. Otherwise run the line's attach with the install's `flume`, which Nix's profile puts on the path (step 2), adding `--json`:

```sh
flume host attach --cloud <address> <code> --json
```

It answers `{"attached":{"host":…,"account":…,"cloud":…,"drives":[{"id":…,"name":…}],"file":…}}` and exits 0, `file` being the account's `host.toml`. Or it answers `refused` with words, exits 1 and writes nothing:

- Where the words are the cloud's refusal of the code, a code that lapsed, was spent or is unknown, ask the person for a new code, which the page's `New code` (or `Take a code`) gives, and attach again with it, asking nothing else.
- Any other refusal is flume's words about this host or the call, such as a call that did not reach the cloud: stop, tell the person those words, and ask for no new code.

**The drives** are those the attach names. Where it names one, take it. Where it names several, ask the person which of them this Mac runs, as one choice of one or more among their names, so they may pick every one; where it names none, stop and say so. Ask it now, alone: which drives the Mac runs decides which repositories you read below, and the wait for them starts before the long first switch. For each drive picked, its id is its `cloud_id` in the flake. Its label, its key in the flake's `drives`, is its name as the runner reads it: the name in lower case, each space and each `_` read as `-`, where that is a name crew accepts (lower-case letters, digits and hyphens, starting with a letter or a digit); otherwise `drive-` followed by the first eight letters and digits of its id, in lower case. So `Elm Garden` is `elm-garden`, and a name that reads as none, with the id `7c9e6679-7425-40de-944b-e07fc1f90ae7`, is `drive-7c9e6679`. Ask the person for no label.

**Their repositories** are the ones the cloud registers to each drive. The attach writes no repositories: `flume host`, the resident, writes them into the account's `host.toml` once it holds the account's connection, under `registered_repositories`, keyed by each drive's id. Read each picked drive's with Nix:

```sh
nix eval --impure --json --expr '(builtins.fromTOML (builtins.readFile "<file>")).registered_repositories."<id>" or null'
```

Where any picked drive's prints `null`, run the install's `flume host` once in the background for every picked drive, and read the file again every few seconds until each picked drive has its list, for at most five minutes. Where a drive's is still `null` after five minutes, stop: the cloud never answered, so name the drive and what you read, and write no repository you guessed. Otherwise each drive's list gives the repository its agents work in, the drive's `blueprints` in the flake:

- **One repository**: that one. A new account's first run registers one.
- **None**, `[]`: as a drive made on the account's page after its first run has none. Offer the person the repositories the Boomdrive App reaches, as A drive with no repository, below, says.
- **Several**: the first of them the person picked in this run (A drive with no repository). Where they picked none of them in this run, as when the setup runs again after a pick of several, or the drive's were picked on the page, step 6 asks the person which one the drive's agents work in.

End the `flume host` you started, whatever you read, before the switch, whose own service holds the connection after.

### A drive with no repository

For each drive picked whose list is `[]`, one drive after another, offer the person the repositories the Boomdrive App reaches for the drive, and add the ones they pick, through the cloud's MCP server, as the person: its `pick` and `add` are the account page's own pick, served to the person's own client. Use none of the person's own GitHub tools for this, no `gh` and no request to GitHub under their token: what the App reaches is what the drive can hold, and GitHub's sign-in comes only at step 5.

**The server.** Its address is `host.toml`'s `cloud_origin` with `/mcp`, so `https://app.boomdrive.dev` gives `https://app.boomdrive.dev/mcp`. Reach it through Claude Code, the coding agent you run in, as the person's own MCP client. Write none of Claude Code's files by hand: its own commands write them.

- Where `claude mcp list` names a server at that address, use it, by its name there.
- Otherwise add it for every session of the person's, under the server's own name:

  ```sh
  claude mcp add --transport http --scope user boomdrive-cloud <address>/mcp
  ```

- Where `claude mcp get <name>` does not read the server as connected, sign the person in: run `claude mcp login <name>` in the background, and tell the person to sign in in their browser, choosing the account this Mac is attached to. Over ssh, `SSH_CONNECTION` set, add `--no-browser`, give the person the address it prints, and where it then asks for the address their browser ends on, ask the person for it and give it to the command. Wait for the sign-in to end.

Then read whether this session can call the server: its `pick` among your tools. Where it cannot, the session loaded its servers before the add, and you cannot restart it yourself. Ask the person, at once, to quit Claude Code and run `claude --continue` in the folder you run in, naming it: that starts a session that loads the server and continues this conversation, this step among it. Ask before they run Claude Code anywhere else in that folder, since `claude --continue` continues the folder's last conversation. In the session that continues, the `flume host` you started has ended with the old one: start the install's `flume host` in the background again where none runs, then go on here.

Another coding agent does the same by its own commands: it adds the server at that address, signs the person in, and is restarted where its session cannot call the server.

**The offer.** Call `pick` with the drive's id. It answers each installation of the Boomdrive App on the account, with its login, its id, its total and the first page of its repositories, fifty to a page, each by its id and its name; its structured content also gives the account's id. For each installation whose total is more than its repositories you have read, call `pick` again with the drive's id, the installation's id and the next page, 2 and then on, until you have read every repository. Keep each name's repository id and installation id as `pick` gave them, and use no id `pick` did not give.

Offer them to the person in one message, by `<owner>/<name>`, one to a line, under each installation's login, and name any installation that GitHub no longer answers for. Name the drive, by its name as the cloud gives it, and say that the first one they pick is where its main level works, and that they may pick several.

`pick`'s other answers end the offer:

- **No installation, or none that reaches a repository**: the App reaches nothing yet. Give the person the account's Repositories page, `<address>/a/<account>/repositories`, `account` the account's id from `pick`'s answer, to install the Boomdrive App on the GitHub account or organisation where their repositories are, and call `pick` again once they say it is done.
- **No such drive**: the person signed in to another account. Ask them to sign in again, choosing the account this Mac is attached to: run `claude mcp logout <name>`, then `claude mcp login <name>` as above, and call `pick` again.
- **The person's role picks no repository**: stop and give the cloud's words. A member whose role adds repositories adds one on the account's page, and the setup runs again.
- **The cloud could not check, or GitHub cannot be reached**: call `pick` once more; where it answers so again, stop and give the cloud's words.

**The adds.** Tell the person that Claude Code will ask them to confirm each repository they picked, in a form of its own. Then, in the order they picked, call `add` with the drive's id and the repository's and its installation's ids from `pick`. Never answer a form for the person: their yes in it is theirs. Each answer:

- **Added**: the cloud registered it to the drive.
- **The drive has it already**: count it as added.
- **Declined**: nothing was added; leave that repository out.
- **The link to the account's Repositories page**: Claude Code showed no form, so nothing is added from it. Give the person the link with the repositories they picked, in their order, to add there, and wait for their word that they are added. Call no more `add`, and count as added the ones they say they added.
- **Any other error**: give the person the cloud's words. Where they say to try again, call `add` once more for that repository; otherwise stop.

Where nothing was added, stop: name the drive, say that no repository was added to it, and write no blueprints repository.

**The wait.** With `flume host` running in the background, started as above where none runs, read `registered_repositories."<id>"` again every few seconds, for at most five minutes, until it holds each repository added. The drive's blueprints repository is the first of them in the order the person picked. Where one has not arrived after the five minutes, stop: name the drive and that repository, and write no blueprints repository. End the `flume host` you started before the switch, as above.

## 4. The Mac's flake

Where `~/.config/nix-darwin/flake.nix` stands and its git log has a commit, skip this step.

A Mac takes crew's stable: GitHub's latest release of `boomdrivedev/crew`, which follows crew's stable and moves only on the person's approval:

```sh
tag=$(curl -fsSL https://api.github.com/repos/boomdrivedev/crew/releases/latest \
  | sed -n 's/^ *"tag_name": *"\([^"]*\)".*/\1/p')
```

Stop if `tag` is empty. Then start the flake from crew's template at that release, set its crew input to that release, since the template names crew with no tag and no release writes one there, and lock it:

```sh
mkdir -p ~/.config/nix-darwin && cd ~/.config/nix-darwin
nix flake init -t "github:boomdrivedev/crew/$tag#darwin"
sed -i '' "s|crew.url = \"github:boomdrivedev/crew\";|crew.url = \"github:boomdrivedev/crew/$tag\";|" flake.nix
grep -q "crew.url = \"github:boomdrivedev/crew/$tag\";" flake.nix
nix flake lock
```

If `grep` finds no crew input at the tag, stop: the template's crew input is not the line this step sets, and the person waits for crew's next release.

If `nix flake init` says the flake has no template `darwin`, stop: that release of crew predates the template, and the person waits for the next one.

The folder is a git repository of its own, so every change is a commit the person can see and undo. Until the switch installs git and `gh`, run them from the flake's own lock:

```sh
nix shell --inputs-from ~/.config/nix-darwin nixpkgs#git nixpkgs#gh
```

Use it as `nix shell … --command git …`; below, `git` and `gh` mean that until step 10. Make the repository and its first commit. Where `git config user.name` gives nothing, give the folder its own name and address first, `git config user.name "$(id -F)"` and `git config user.email "$(id -un)@$(hostname -s)"`:

```sh
git init -q && git add flake.nix flake.lock && git commit -q -m "This Mac's flake, from crew's $tag"
```

The flake is pushed nowhere unless the person asks: it names their repositories and accounts.

## 5. GitHub's sign-in

```sh
gh auth status
```

Where it says no account is signed in:

```sh
gh auth login --web --git-protocol https --hostname github.com
```

It prints a one-time code and waits until the person enters it at `https://github.com/login/device`. Run it in the background, tell the person the code and the address, and wait for it to end.

## 6. The choices

Ask once, in one message, with your proposal for each, and take the person's answer as it comes. On a Mac attached at step 3, ask for neither the repositories nor the drive's name: each drive and its repositories came from its account, and a drive's name below means its label.

- **The repositories**, only on a Mac with no attach, from `gh repo list --limit 100 --json nameWithOwner,updatedAt`, newest first: the first one they choose is the drive's blueprints repository, where its main level works.
- **The drive's name**, only on a Mac with no attach: lower-case letters, digits and hyphens, starting with a letter or a digit. Propose the first repository's name in that form.
- **Which repository a drive's agents work in**, only on a Mac attached at step 3, one question for each drive picked whose cloud registers several repositories to it and of which the person picked none at step 3, as one choice among them. Propose the one named `blueprints`, `<owner>/blueprints`, where one stands, else the first the cloud lists. Ask it in the person's words, with the drive's name as the cloud gives it, such as "Which repository do Oak's agents work in? They keep the drive's own plans and design there.", and never name a blueprints repository as a term they must know.
- **The state repository**, which holds each drive's plan and run record: propose `<login>/crew-state`, private, where `<login>` is `gh api user --jq .login`.
- **The review links' host**: `localhost`, or this Mac's Tailscale name where Tailscale runs, its `Self.DNSName` in `tailscale status --json` without the final dot.

Ask for nothing else. The same message tells the person, and asks for neither:

- **The name crew gives their Claude sign-in**, the one every role runs under: the GitHub login in lower case, so `Alice-W` is `alice-w`. A GitHub login holds only letters, digits and hyphens, so this is always a name crew accepts.
- **The Mac's new name**, only where `hostname -s` is not a name crew accepts, as `Alices-MacBook-Pro` is not: read it as step 3 reads a drive's name, in lower case with each space and each `_` read as `-`, so `Alices-MacBook-Pro` is `alices-macbook-pro`. Say why in one sentence: crew finds this Mac by its name and takes only lower-case letters, digits and hyphens. Name the old name and the new one, and say that the Mac's name in System Settings' Sharing stays as it is. Where `hostname -s` is already a name crew accepts, say nothing of it.

Where that reading still gives no name crew accepts, as `Mac+1` gives none, stop before step 7: name what `hostname -s` gave, say it reads as no name crew accepts, and write no name you guessed. Where the person answers with a name of their own for either, take it, read the same way, and stop as above where it reads as none.

## 7. The state repository

```sh
gh repo view <state>
```

Where it says it could not find the repository, make it, private and empty; crew starts each drive's branch in it at step 12:

```sh
gh repo create <state> --private
```

Any other failure is one you cannot read through: stop and say it.

## 8. The choices into the flake

Edit only the `let` at the top of `outputs` in `~/.config/nix-darwin/flake.nix`:

- `host`: the Mac's name in crew's form: `hostname -s` where crew accepts it, else the new name step 6 told the person. Where it differs from `hostname -s`, also add `networking.hostName = host;` and `networking.localHostName = host;` beside `system.primaryUser`, so the switch makes it the name `hostname -s` gives, and leave `networking.computerName` unset, so the name in Sharing stays.
- `user`: `id -un`.
- `drives`: one entry for each drive, keyed by its label, in the form of its Mac, in place of the template's `elm`. On a Mac with no attach, the one drive the person named, its `repositories` the chosen repositories, the blueprints repository first: `drives = { <drive> = { repositories = [ "<owner>/<name>" … ]; }; };`. On a Mac attached at step 3, each drive picked, its `cloud_id` its id and its `blueprints` the repository its agents work in, from step 3 or the person's answer at step 6, each a quoted string, and no list of repositories, which the cloud's page keeps: `drives = { <label> = { cloud_id = "<id>"; blueprints = "<owner>/<name>"; }; … };`.
- `state` and `link_host`: the choices.
- `accounts`: every role on the name step 6 told the person crew gives their Claude sign-in.

Then commit it, naming the drives: `git commit -q -am "The drives <labels> on <host>"`, or `"The drive <label> on <host>"` for one.

## 9. The switch

Tell the person the dialog will ask for their password, then:

```sh
SUDO_ASKPASS="$askpass" sudo -A /nix/var/nix/profiles/default/bin/nix run \
  --inputs-from ~/.config/nix-darwin nix-darwin#darwin-rebuild -- \
  switch --flake ~/.config/nix-darwin#<host>
```

It can take many minutes on a first switch: run it in the background and wait for it. Where nix-darwin refuses files under `/etc` it would manage, it names them; move each as its own words say, and switch again:

```sh
SUDO_ASKPASS="$askpass" sudo -A mv /etc/<file> /etc/<file>.before-nix-darwin
```

Where it ends with `permission denied when trying to update apps`, the switch is the person's: hand it over as A switch that is the person's (under The password) says, switching no more yourself and moving no file. Any other failure: report nix-darwin's words and change nothing else. Every later switch runs the system's own `darwin-rebuild`:

```sh
SUDO_ASKPASS="$askpass" sudo -A /run/current-system/sw/bin/darwin-rebuild switch --flake ~/.config/nix-darwin#<host>
```

## 10. The install's copy goes

The install added Boomdrive's tools to the person's profile, which comes before the system's on the path, so a later release in the flake would never reach it. Take them out with the install's own command, which keeps Nix and the cache:

```sh
SUDO_ASKPASS="$askpass" DISPLAY=:0 \
  sh -c "$(curl -fsSL https://github.com/boomdrivedev/boomdrive/releases/latest/download/install.sh)" install --uninstall --yes
```

From here, use the system's tools, in `/run/current-system/sw/bin`, putting it first on your path where a command is not found. Check that `command -v crew flume sluice gh git` names that folder for each. Then let git use GitHub's sign-in:

```sh
gh auth setup-git
```

## 11. The other sign-ins

- **Pending You**: where the `Sign-in:` line of `pendingyou status` does not begin `ok`, sign in as that line says (`pendingyou-signin`), the person finishing it in their browser.
- **Claude Code**: where `claude` is not found, install it with Claude Code's own installer, `curl -fsSL https://claude.ai/install.sh | bash`, which puts it in `~/.local/bin`, where crew's agents find it. Where `claude auth status --json` does not give `"loggedIn": true`, run `claude auth login`; where it needs a terminal, give the person that one line to run in their own.

## 12. The drives

For each drive in the flake's `drives`, drive by drive:

```sh
crew state init <drive>
crew main up <drive>
crew console up <drive>
```

`crew state init` makes the drive's branch in the state repository, and leaves one that stands. Then read where the drives' code is, the runner's repository root, once, from the flake the switch used:

```sh
nix eval --raw ~/.config/nix-darwin#darwinConfigurations.<host>.config.services.boomdrive.settings.repository_root
```

On a Mac with its own flake, that flake's folder takes the place of `~/.config/nix-darwin`. It prints a folder, `~/Boomdrive` where the flake gives no root of its own; write the person's home in it as `~`. Every drive's code is in that one folder.

End by telling the person, in a few short lines, where each drive's console is (the herdr session named by the drive's label, its `console` workspace), what a drive's agents do (the operator is their one door, the planner plans the work, the design agent keeps the design, and ops lands what they approve), and, in one line, where the drives' code is: that folder, each repository at `<owner>/<name>` under it, copies the runner keeps current for them to read, while their own work stays in their own clones. Where the evaluation fails, say what you could not read, in Nix's words, and name no folder.

## A Mac with its own nix-darwin flake

Where `/run/current-system/darwin-version` stands, the Mac already has a flake, the person's. Ask where it is (a choice). Add to it, with the template as your model (`nix flake init -t "github:boomdrivedev/crew/$tag#darwin"` in a scratch folder, read and then removed): crew's input at the tag, following its `nix-darwin` and `nixpkgs` only where the person agrees, `crew.darwinModules.boomdrive-crew` among its modules, `services.crew.host`, and `services.boomdrive-crew` with its settings, `services.boomdrive-crew.drives` among them, each drive by its label with its `repositories` or, on an attached Mac, its `cloud_id` and `blueprints`. `services.crew.host` is the Mac's name as step 8 gives `host`, in crew's form, told to the person as step 6 tells it. Where it differs from `hostname -s`, set `networking.hostName` and `networking.localHostName` to it in the person's flake; where that flake already sets either, change that line in place, since Nix refuses a second definition. Make no second flake: the person's flake is the one place this host's choices live. Skip steps 2, 4 and 10, but where the line carries an attach and no `flume` is on the path, take step 2's install for step 3's attach, and step 10 after the switch. Its first switch, run as root, passes the cache, which Nix takes from root:

```sh
SUDO_ASKPASS="$askpass" sudo -A /run/current-system/sw/bin/darwin-rebuild switch --flake <folder>#<host> \
  --option extra-substituters https://boomdrive.cachix.org \
  --option extra-trusted-public-keys boomdrive.cachix.org-1:vHLgmasPg2jKqkvPXWOOrYzspoGL2xxsW4fAuHBtiag=
```

Where `/usr/local/bin/determinate-nixd` stands, Determinate's Nix runs the Mac, and nix-darwin must leave Nix alone: the flake sets `nix.enable = false` and no `nix.settings`, the cache staying in Determinate's `nix.custom.conf`. This holds for a new flake from the template too: take its `nix.settings` out and set `nix.enable = false`.

## The password

Your shell has no terminal, so `sudo` reads the password through a helper, `SUDO_ASKPASS`, that shows macOS's own dialog. Write it in a temporary folder before the first command that needs it:

```sh
askdir=$(mktemp -d) && askpass=$askdir/askpass
cat >"$askpass" <<'EOF'
#!/bin/sh
exec /usr/bin/osascript -e 'text returned of (display dialog "Setting up crew needs your Mac password." default answer "" with hidden answer with title "crew" with icon caution)'
EOF
chmod 700 "$askpass"
```

`sudo -A` uses it; a script that runs `sudo` itself uses it only where `DISPLAY` is set too, hence `DISPLAY=:0`. The dialog may ask more than once in one command. Remove the folder, `rm -rf "$askdir"`, once the setup or change is done. Never write, log or repeat a password.

### A switch that is the person's

You run every switch, the person typing only their password in the dialog. A switch is the person's in three cases alone:

- **Over ssh**: `SSH_CONNECTION` is set. The dialog shows on the Mac's screen, not to the person, and nix-darwin's update of the Mac's apps needs Full Disk Access there.
- **The helper fails at once**, before any dialog shows: no dialog can show from your session.
- **macOS refuses your app**: a switch you ran ended with nix-darwin's `permission denied when trying to update apps`. macOS will not let the app you run in update the Mac's apps. The person runs the switch in Terminal, macOS's own terminal, which asks once to manage apps. Do not ask them to let your app manage apps and switch again: that grant outlasts the setup and may need the app reopened, which ends your session.

Before you hand a switch over, read the system's generation, `readlink /run/current-system`. Then tell the person, in your own short words:

- that this step is theirs, and why: which of the three cases it is;
- what the switch does, such as "so sluice signs this Mac's results with its new key";
- the one command, whole, with the host filled in, to paste into a terminal on the Mac, Terminal where macOS refused your app. It runs plain `sudo`. Before the Mac's first switch it is `sudo /nix/var/nix/profiles/default/bin/nix run --inputs-from ~/.config/nix-darwin nix-darwin#darwin-rebuild -- switch --flake ~/.config/nix-darwin#<host>`; after it, `sudo /run/current-system/sw/bin/darwin-rebuild switch --flake ~/.config/nix-darwin#<host>`. On a Mac with its own flake, its folder stands for `~/.config/nix-darwin`, and its first switch with crew carries that section's two `--option`s. A rollback handed over in the same cases is `sudo /run/current-system/sw/bin/darwin-rebuild --rollback`;
- that where macOS asks to let Terminal manage apps, they allow it and run the line again;
- to tell you when it has ended.

Once they say it ended, read `readlink /run/current-system` again, then what the switch was to change, such as `~/.config/sluice/config.toml` holding the Mac's `[signing]`, and say what you read. Where the generation did not move, or the change does not hold, say which and ask for the switch's last lines; guess nothing.

## Keeping the flake

On a Mac this skill set up, the flake at `~/.config/nix-darwin` is where every change to its crew is made. No tool's file is written by hand: crew's teams file and sluice's host file are links the switch makes. Each change is an edit of the `let`, or of the system module where its entry says so, a commit, and a switch (step 9) you run, each switch the person's password. A flake started from a release before `drives` gives its one drive as `drive`, with its repositories beside it in the `let`: the module reads it as that one drive under `drives`, so edit that drive's repositories where they stand, until a drive is added.

- **Add a drive**: on an attached Mac, read the drives the account's `host.toml` names, a drive made on the cloud's page reaching it with no new attach, and take those whose id no drive in the flake's `drives` gives as its `cloud_id`. One is taken; several are asked as step 3 asks, which of them the Mac runs; where none is left, tell the person the Mac runs every drive of their account, and that a drive is made on the cloud's page. Give each its label and the repository its agents work in as steps 3 and 6 give them, asking in one message where the cloud registers several. On a Mac with no attach, ask the drive's repositories and name as step 6 asks them. Add each to `drives` in the form of its Mac, as step 8 writes it, leaving every other drive as it stands; where the flake gives its one drive as `drive`, move it into `drives` as it stands, its repositories with it, in the same commit. Commit, naming the drives added, switch, and start each as step 12 starts a drive, telling the person where its console is.
- **Remove a drive**: take its agents down first, `crew main down <drive>` and `crew console down <drive>`, then take its entry out of `drives`, commit and switch, leaving every other drive as it stands. Its state branch and its checkouts stay where they are, so adding it back later finds its plan.
- **Add or remove a repository** of a drive: on an attached Mac, pick it or remove it on the cloud's page, with no edit and no switch; the runner keeps it and crew reads it at its next load. On a Mac with no attach, edit that drive's `repositories`.
- **Move a drive's main level to another of its repositories**, on an attached Mac: edit that drive's `blueprints`, the one edit of its repositories. It must be one the page registers to the drive: crew refuses the drive while it is not, naming it, as it does when that repository is removed on the page.
- **Attach a Mac set up with no attach**: attach it with a line's code as step 3 does, taking the drive this Mac runs among those the attach names, then give that drive, in `drives`, its `cloud_id` and `blueprints` in place of its `repositories`, as step 8 writes an attached Mac's drive.
- **Change the review links' host**: edit `link_host`.
- **Change a role's Claude account**: edit `accounts`. Roles in one herdr session share one account, and the switch refuses otherwise, naming them.
- **Give sluice this Mac's signing key**, when a drive repository's sluice policy is to count this Mac's runs. The key and the policy are sluice's: its `setting-up-sluice` skill, peers profile (`plugins/sluice/skills/setting-up-sluice/references/profiles/peers.md` in `boomdrivedev/sluice`), says how each is made. Its step 2 is done here in the flake, by its own way. Each part reads what stands and skips what it would make:
  - **The signer**: the name the repository's policy, its `.config/sluice.toml`, gives this Mac's kind of host; where it names none yet, `sessions`, sluice's name for the hosts agents work on.
  - **The key**: where `~/.config/sluice/signing` does not stand, make it as that profile's step 1 says. A key that stands is kept.
  - **The edit**: `services.sluice.settings.signing = { signer = "<signer>"; key = "~/.config/sluice/signing"; };` in the flake's system module, beside `services.boomdrive-crew`; then commit, and run the switch yourself (step 9). A flake that already sets it to that signer and key gets no edit and no switch. On a Mac with its own nix-darwin flake, the same edit goes in the person's flake, beside its `services.boomdrive-crew`.
  - **The check**: `~/.config/sluice/config.toml` now holds `[signing]` with that signer and key.
  - **The line**: give the key's allowed-signers line, as that profile's step 3 gives it, for the repository's policy, whose landing is that profile's step 4.
- **Take a new release of crew**: crew's stable is the one release a Mac takes. Read the tag of GitHub's latest release with step 4's `curl` and `sed`, and stop if `tag` is empty. Where the crew input in `inputs` already names that tag, `github:boomdrivedev/crew/<tag>`, tell the person the Mac runs crew's stable, and change nothing. Otherwise read that release's notes at `https://github.com/boomdrivedev/crew/releases/tag/<tag>`, which timber's publish renders for each version it tags, set the crew input's tag in `inputs` to it, since the flake names its crew's tag itself and no release writes it, run `nix flake update crew`, commit and switch. Where the notes say a release of flume or sluice starts with no state, drain each drive first, as the notes say. Never take main, a branch, or a tag that GitHub's latest release is not, even one newer: a later tag may be a version only crew's beta has held.
- **Undo a change**: `git revert` its commit and switch, or roll back as root: `SUDO_ASKPASS="$askpass" sudo -A /run/current-system/sw/bin/darwin-rebuild --rollback`.

## Never

- Write a tool's file by hand, crew's teams file and sluice's host file among them. sluice's signing key is no tool's file: sluice's own guide makes it (Keeping the flake).
- Run `crew drive set` or `boomdrive setup` on this Mac: its flake sets the drives up.
- Push the Mac's flake anywhere the person has not asked.
- Ask the person to run what you can run yourself.
