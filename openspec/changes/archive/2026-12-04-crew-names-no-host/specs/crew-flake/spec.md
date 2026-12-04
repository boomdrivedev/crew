# Spec Delta

## ADDED Requirements

### Requirement: The module names the host's link host
The module SHALL declare `services.crew.settings.link_host`, `localhost` or a host name, with no default. It SHALL fail evaluation for a value that is no host name, such as a URL. Where a host gives no `link_host`, the file SHALL have no such key.

#### Scenario: A Tailscale name
- **WHEN** `services.crew.settings.link_host` is `host-a.tail1234.ts.net`
- **THEN** the module's file gives `link_host` `host-a.tail1234.ts.net`, and crew loads it

#### Scenario: A URL
- **WHEN** `services.crew.settings.link_host` is `https://host-a.tail1234.ts.net`
- **THEN** evaluation fails

#### Scenario: No link host
- **WHEN** a host gives no `services.crew.settings.link_host`
- **THEN** the module's file has no `link_host` key

### Requirement: The module names the kits whose deployer offers deploys on the host
The module SHALL declare `services.crew.settings.deployers` as a list of repositories, each `owner/name`, with no default. It SHALL fail evaluation for an entry that is no `owner/name`. Where a host gives no `deployers`, the file SHALL have no such key.

#### Scenario: One kit
- **WHEN** `services.crew.settings.deployers` is `[ "alder/site" ]`
- **THEN** the module's file gives `deployers` `["alder/site"]`, and crew loads it

#### Scenario: A name with no owner
- **WHEN** `services.crew.settings.deployers` is `[ "site" ]`
- **THEN** evaluation fails

#### Scenario: No deployers
- **WHEN** a host gives no `services.crew.settings.deployers`
- **THEN** the module's file has no `deployers` key
