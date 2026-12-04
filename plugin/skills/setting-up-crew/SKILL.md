---
name: setting-up-crew
description: Set crew up on an Apple silicon Mac from the quick start's one line, and keep that Mac's flake after. It installs Nix, starts the Mac's own nix-darwin flake from crew's template at crew's newest release, fills in the person's choices, makes the drive's state repository, switches the Mac to the flake and starts the drive's agents. Use when a person asks to set up crew or Boomdrive on their Mac, gives the quick start's line, or, on a Mac this skill set up, asks to add or remove a repository, change a role's Claude account or the review links' host, take a new release of crew, or undo such a change.
---

# Setting up crew on a Mac

You set this Mac up to run one drive of crew's: its agents in herdr, its plan in a state repository on GitHub, and everything installed by the Mac's own flake. You do the work. Take the steps in order. Each step first reads what already stands and skips what it would make, so running this again changes nothing. Where you cannot read something a step depends on, stop and tell the person what you could not read.

## What you ask the person

Ask only for these, each as one action, and do everything else yourself:

- **Their Mac password**, for each command that runs as root: the install, each switch, and moving a file under `/etc`. It is typed in macOS's own dialog (see The password, below), never to you.
- **Their sign-ins**: GitHub (step 4), Pending You and Claude Code (step 10).
- **A payment**: a Claude plan, where Claude Code is not signed in and they have none.
- **Their choices** (step 5): the repositories, the drive's name, the state repository, the Claude account's name, the host the review links open on, and the Mac's name where it is not one crew accepts.

## 1. The Mac

```sh
uname -sm
```

It must print `Darwin arm64`. Otherwise stop: this skill sets up an Apple silicon Mac, and nixpkgs builds nothing for an Intel Mac. A NixOS machine or another Linux host is not set up by this skill.

Then read whether the Mac runs nix-darwin already: `/run/current-system/darwin-version` stands where it does. If it does, follow A Mac with its own nix-darwin flake, below, in place of steps 2, 3 and 9.

## 2. Nix and the set

Where `/nix/var/nix/profiles/default/bin/nix` stands and `nix config show` holds `boomdrive.cachix.org` in `substituters` or `extra-substituters`, skip this step.

Tell the person in two lines what the install does: it installs Nix where the Mac has none, trusts the family's cache, and adds Boomdrive's tools to their profile for the first switch, which step 9 takes out again. Then run Boomdrive's one install, with the password helper:

```sh
SUDO_ASKPASS="$askpass" DISPLAY=:0 \
  sh -c "$(curl -fsSL https://github.com/boomdrivedev/boomdrive/releases/latest/download/install.sh)" install --yes
```

Your shell does not read Nix's profile on its own until a new session. Until the switch, start each command that runs `nix` with:

```sh
. /nix/var/nix/profiles/default/etc/profile.d/nix-daemon.sh
```

## 3. The Mac's flake

Where `~/.config/nix-darwin/flake.nix` stands and its git log has a commit, skip this step.

crew's newest release is GitHub's latest release of `boomdrivedev/crew`:

```sh
tag=$(curl -fsSL https://api.github.com/repos/boomdrivedev/crew/releases/latest \
  | sed -n 's/^ *"tag_name": *"\([^"]*\)".*/\1/p')
```

Stop if `tag` is empty. Then start the flake from crew's template at that release, and lock it:

```sh
mkdir -p ~/.config/nix-darwin && cd ~/.config/nix-darwin
nix flake init -t "github:boomdrivedev/crew/$tag#darwin"
nix flake lock
```

If `nix flake init` says the flake has no template `darwin`, stop: that release of crew predates the template, and the person waits for the next one.

The folder is a git repository of its own, so every change is a commit the person can see and undo. Until the switch installs git and `gh`, run them from the flake's own lock:

```sh
nix shell --inputs-from ~/.config/nix-darwin nixpkgs#git nixpkgs#gh
```

Use it as `nix shell … --command git …`; below, `git` and `gh` mean that until step 9. Make the repository and its first commit. Where `git config user.name` gives nothing, give the folder its own name and address first, `git config user.name "$(id -F)"` and `git config user.email "$(id -un)@$(hostname -s)"`:

```sh
git init -q && git add flake.nix flake.lock && git commit -q -m "This Mac's flake, from crew's $tag"
```

The flake is pushed nowhere unless the person asks: it names their repositories and accounts.

## 4. GitHub's sign-in

```sh
gh auth status
```

Where it says no account is signed in:

```sh
gh auth login --web --git-protocol https --hostname github.com
```

It prints a one-time code and waits until the person enters it at `https://github.com/login/device`. Run it in the background, tell the person the code and the address, and wait for it to end.

## 5. The choices

Ask once, in one message, with your proposal for each, and take the person's answer as it comes:

- **The repositories**, from `gh repo list --limit 100 --json nameWithOwner,updatedAt`, newest first: the first one they choose is the drive's blueprints repository, where its main level works.
- **The drive's name**: lower-case letters, digits and hyphens, starting with a letter or a digit. Propose the first repository's name in that form.
- **The state repository**, which holds the drive's plan and run record: propose `<login>/crew-state`, private, where `<login>` is `gh api user --jq .login`.
- **The Claude account's name**, the name crew gives the Claude sign-in every role runs under: propose the GitHub login in the drive's name's form.
- **The review links' host**: `localhost`, or this Mac's Tailscale name where Tailscale runs, its `Self.DNSName` in `tailscale status --json` without the final dot.
- **The Mac's name**, only where `hostname -s` is not in the drive's name's form, as `Alices-MacBook-Pro` is not: propose it in that form. The flake then sets it, and the switch makes it the Mac's name.

## 6. The state repository

```sh
gh repo view <state>
```

Where it says it could not find the repository, make it, private and empty; crew starts the drive's branch in it at step 11:

```sh
gh repo create <state> --private
```

Any other failure is one you cannot read through: stop and say it.

## 7. The choices into the flake

Edit only the `let` at the top of `outputs` in `~/.config/nix-darwin/flake.nix`:

- `host`: `hostname -s`, or the Mac's name chosen at step 5. Where the person chose one, also add `networking.hostName = host;` and `networking.localHostName = host;` beside `system.primaryUser`.
- `user`: `id -un`.
- `drive`, `repositories`, `state` and `link_host`: the choices.
- `accounts`: every role on the Claude account's name.

Then commit it: `git commit -q -am "The drive <drive> on <host>"`.

## 8. The switch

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

Any other failure: report nix-darwin's words and change nothing else. Every later switch runs the system's own `darwin-rebuild`:

```sh
SUDO_ASKPASS="$askpass" sudo -A /run/current-system/sw/bin/darwin-rebuild switch --flake ~/.config/nix-darwin#<host>
```

## 9. The install's copy goes

The install added Boomdrive's tools to the person's profile, which comes before the system's on the path, so a later release in the flake would never reach it. Take them out with the install's own command, which keeps Nix and the cache:

```sh
SUDO_ASKPASS="$askpass" DISPLAY=:0 \
  sh -c "$(curl -fsSL https://github.com/boomdrivedev/boomdrive/releases/latest/download/install.sh)" install --uninstall --yes
```

From here, use the system's tools, in `/run/current-system/sw/bin`, putting it first on your path where a command is not found. Check that `command -v crew flume sluice gh git` names that folder for each. Then let git use GitHub's sign-in:

```sh
gh auth setup-git
```

## 10. The other sign-ins

- **Pending You**: where the `Sign-in:` line of `pendingyou status` does not begin `ok`, sign in as that line says (`pendingyou-signin`), the person finishing it in their browser.
- **Claude Code**: where `claude` is not found, install it with Claude Code's own installer, `curl -fsSL https://claude.ai/install.sh | bash`, which puts it in `~/.local/bin`, where crew's agents find it. Where `claude auth status --json` does not give `"loggedIn": true`, run `claude auth login`; where it needs a terminal, give the person that one line to run in their own.

## 11. The drive

```sh
crew state init <drive>
crew main up <drive>
crew console up <drive>
```

`crew state init` makes the drive's branch in the state repository, and leaves one that stands. End by telling the person, in two or three lines, where the console is (the herdr session named for the drive, its `console` workspace) and what the drive's agents do: the operator is their one door, the planner plans the work, the design agent keeps the design, and ops lands what they approve.

## A Mac with its own nix-darwin flake

Where `/run/current-system/darwin-version` stands, the Mac already has a flake, the person's. Ask where it is (a choice). Add to it, with the template as your model (`nix flake init -t "github:boomdrivedev/crew/$tag#darwin"` in a scratch folder, read and then removed): crew's input at the tag, following its `nix-darwin` and `nixpkgs` only where the person agrees, `crew.darwinModules.boomdrive-crew` among its modules, `services.crew.host`, and `services.boomdrive-crew` with its five settings. Make no second flake: the person's flake is the one place this host's choices live. Skip steps 2, 3 and 9. Its first switch, run as root, passes the cache, which Nix takes from root:

```sh
SUDO_ASKPASS="$askpass" sudo -A darwin-rebuild switch --flake <folder>#<host> \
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

Where no dialog can show, as over ssh (`SSH_CONNECTION` is set) or where the helper fails at once, give the person the one line to run in their own terminal, with plain `sudo`, and read its outcome after.

## Keeping the flake

On a Mac this skill set up, the flake at `~/.config/nix-darwin` is where every change to its crew is made. No tool's file is written by hand: crew's teams file is a link the switch makes. Each change is an edit of the `let`, a commit, and a switch (step 8), each switch the person's password:

- **Add or remove a repository**, or change the review links' host: edit `repositories` or `link_host`.
- **Change a role's Claude account**: edit `accounts`. Roles in one herdr session share one account, and the switch refuses otherwise, naming them.
- **Take a new release of crew**: read its notes on GitHub (`https://github.com/boomdrivedev/crew/releases`), set the crew input's tag in `inputs` to it, run `nix flake update crew`, commit and switch. Where the notes say a release of flume or sluice starts with no state, drain the drive first, as the notes say.
- **Undo a change**: `git revert` its commit and switch, or `darwin-rebuild --rollback` as root.

## Never

- Write a tool's file by hand, crew's teams file among them.
- Run `crew drive set` or `boomdrive setup` on this Mac: its flake sets the drive up.
- Push the Mac's flake anywhere the person has not asked.
- Ask the person to run what you can run yourself.
