# -*- coding: utf-8 -*-
{
    "name": "XCall Contacts",
    "version": "19.0.1.1.0",
    "summary": "Log XCall calls on contacts with call info and audio recording",
    "description": """
XCall Contacts
====================
Extends **XCall Connector**: every incoming/outgoing call event is matched
to a **contact** by phone number, and the call is logged where your team works.

- **Smart matching** - the caller number is normalized (E.164) and matched against
  contacts. If nothing matches, a new contact is created automatically, so no call
  is ever lost.
- **Holding-aware** - when the matched contact belongs to a holding, the call is
  routed to the holding (requires a contact-hierarchy module; otherwise the contact
  itself is used).
- **Chatter log** - a single message is posted on the contact with the main call
  info (direction, duration, status, operator) plus an **audio player** and a
  collapsible details block.
- **Call Recordings tab** - every call of a contact is listed on a dedicated tab
  with an inline audio player.
- **Late audio** - when the recording finishes transcoding on the server, it is
  attached to the same chatter message automatically.

Requirements
------------
Depends on **XCall Connector**. A XCall account and server are required.
""",
    "author": "Levelix",
    "maintainer": "Levelix",
    "support": "100levelix@gmail.com",
    "category": "Sales",
    "license": "LGPL-3",
    "depends": [
        "levelix_Xcalls_connector",
        "mail",
        "phone_validation",
    ],
    "data": [
        "security/ir.model.access.csv",
        "views/levelix_contact_views.xml",
    ],
    "images": [
        "static/description/banner.png",
    ],
    "installable": True,
    "auto_install": False,
}
