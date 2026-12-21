---
title: "I Hate Contact Forms Too"
date: "2026-11-01T11:34:21"
modified: "2026-12-21T05:31:43"
slug: "i-hate-contact-forms-too"
url: "https://manuherran.com/i-hate-contact-forms-too/"
wordpress_id: 6914
author: "Manu Herrán"
categories: ["Article", "English"]
tags: ["Offtopic"]
featured_image: "cabecera-formularios-blanco.png"
excerpt: "Versión en español Yes, I hate contact forms too. Those little boxes that appear on websites, inviting us to enter our name, email address, and …"
---

# I Hate Contact Forms Too

[Versión en español](https://manuherran.com/yo-tambien-odio-los-formularios-de-correo/)

Yes, I hate contact forms too. Those little boxes that appear on websites, inviting us to enter our name, email address, and a message, before finally clicking a button that says “Send.” Sounds simple, doesn’t it?

Well, it isn’t. This is one of those little wonders of modern computing that manage to turn an elementary task into a technological adventure of epic proportions. And, of course, spam is largely responsible for their existence.

I’ve been managing websites for decades, and I’ve lost count of the hours I’ve spent configuring, repairing, and repairing contact forms all over again. The most frustrating thing is that, even when you finally get them working, there’s no guarantee they’ll still work six months later. They can stop working without your noticing, and meanwhile you may be losing messages from people who want to get in touch with you.

## The Extraordinary Complexity of Sending a Simple Message

Imagine someone visits my website because they’re interested in one of my projects and want to collaborate, make a proposal, or simply ask a question. They carefully compose a message, enter their email address, and click “Send.” The website responds: “Your message has been sent successfully.” Perfect. The visitor leaves satisfied, but I may never receive anything.

How is this possible? Because behind that seemingly innocent button lies a surprising number of mechanisms that all have to work correctly and that, in many cases, depend on different systems and organizations.

I’ve compiled an inventory of 74 possible failures associated with WordPress contact forms. I don’t claim that the list is exhaustive, that all these failures are equally common, or that they necessarily represent independent causes. Some involve configuration errors, others concern infrastructure, and still others are situations in which the system appears to work correctly but fails to produce the expected result. The number doesn’t tell us the probability of losing a message, but it illustrates just how many mechanisms something apparently trivial can depend on. Let’s examine some of them.

## First Stop: The Form Itself

To begin with, the form may be built using a WordPress plugin, and that plugin may be misconfigured, outdated, or incompatible with the current version of WordPress or PHP. It may also have stopped receiving maintenance, conflict with another plugin, or malfunction after an automatic update.

Perhaps it depends on JavaScript, and a browser error prevents it from working. Perhaps a caching system is serving an outdated version of the page, or an antispam system decides that the visitor is a robot and rejects the message. The form may even appear to work, while a request to the server has silently failed and the message has never been processed.

We already have an interesting collection of possibilities, and we haven’t even started sending an email yet.

## Second Stop: Who the Hell Are We Writing To?

Let’s suppose the form works. Now we need to check the email configuration, because the recipient’s address may be misspelled, outdated, or associated with a domain we no longer use.

The form may also be configured to send messages to a former website administrator, the sender’s email field may be incorrectly mapped, or the address used as the sender may not be authorized to send messages from that domain.

There may even be several recipients, one of whom is incorrect, or an account that technically still exists but is no longer monitored. These problems are particularly difficult to detect because no software needs to malfunction: the system merely has to continue doing correctly something we no longer want it to do.

## Third Stop: WordPress Needs Someone to Send the Email

This is where things start getting really interesting. WordPress is not, in itself, an email service. It normally uses a sending function, `wp_mail()`, which depends on the configuration of WordPress, PHP, and the available email infrastructure.

In a conventional installation, the server may have a mail transfer agent such as Exim, Postfix, or Sendmail. That software may be misconfigured, disabled, or affected by a server update. The hosting provider may impose restrictions, a sending limit may have been exceeded, or the connections required to transmit the message may fail.

Other configurations use an authenticated SMTP service or an external API. In those cases, the problem may involve a changed password, a suspended account, expired credentials, or a security policy modified by the provider.

So we encounter another fascinating feature: the form can be perfectly configured and still stop working because of a change made to a system we don’t even control.

## Fourth Stop: Now We Need the Rest of the Internet’s Permission

Suppose our server manages to send the email. Are we finished? Of course not, because now we enter the wonderful world of email authentication and reputation systems.

We have SPF, DKIM, and DMARC, three mechanisms concerned with authorization, authentication, and the handling of messages sent on behalf of a domain. Incorrect configuration may cause emails to be rejected or treated as suspicious. DNS records and the security policies of receiving servers also come into play.

Then there are blocklists and reputation systems. Perhaps our server has been used to send spam and its IP address has acquired a poor reputation. Maybe our website has been compromised, a vulnerable plugin has allowed mass mailing, or someone has obtained the credentials of an email account.

But there’s an even more irritating possibility: perhaps we’ve done absolutely nothing wrong. In shared hosting environments, several customers may use the same sending infrastructure. Another customer may have sent spam, deliberately or unintentionally, damaging the reputation of a shared IP address.

It’s worth clarifying that appearing on a blocklist doesn’t necessarily mean that all emails will be rejected. Each service applies its own criteria, consults different reputation systems, and follows policies that may change over time. Which, naturally, introduces yet another layer of uncertainty.

## Fifth Stop: The Email Has Left, but It Hasn’t Arrived Yet

Our message has overcome all the previous obstacles, but it still has to pass through the recipient’s incoming mail systems. The receiving server may reject it, accept it and classify it as spam, place it in quarantine, or temporarily delay delivery. It may also apply a filtering rule that moves it to an unexpected folder, encounter a full mailbox, discover that the account has been closed, or attempt to use an incorrectly configured automatic forwarding rule.

Here we encounter a distinction that I consider fundamental: recording a message, sending it, getting a server to accept it, receiving it, and reading it are different events. We can even distinguish between saving the message on the website, requesting that it be sent, obtaining acceptance from the receiving server, and locating it in the inbox. Each event provides different evidence, and none necessarily guarantees the next.

In particular, a sending function may return a successful result without that meaning the message has reached its final recipient. The server that accepts it may process it later, reject it at another stage, or classify it in a way that prevents anyone from ever seeing it.

So when a contact form announces that “Your message has been sent successfully,” we should ask exactly what that statement means and what evidence the system has to support it. In many cases, all it knows is that it has successfully handed the message to the next component in the chain, which is considerably less than the visitor believes they are being told.

## Sixth Stop: The Sender’s Ordeal

So far, we’ve considered the problem from the website administrator’s perspective, but let’s also think about the person writing the message. Someone may spend twenty minutes composing an important email, perhaps a collaboration proposal, a carefully considered suggestion, or a complex inquiry. When they click “Send,” the form may clear all the fields, and if the message is lost and no copy exists, the visitor may have lost all their work as well.

That’s why some forms offer to automatically send a copy to the sender, which seems like a reasonable solution until we notice one small detail: that copy is sent using the very same email system that we’ve just established can fail in dozens of ways. In other words, we’ve tried to solve the problem of an email not arriving by sending another email. I admire the circular elegance of this solution.

A safer alternative would be to let visitors copy or download their message, regardless of whether the email system works. We could even temporarily preserve the content in the browser while the process is completed, so that an error doesn’t force them to write everything again.

## Seventh Stop: The Really Worrying Part

Now we come to what I consider the most serious problem. Imagine someone wants to participate in a project we’ve been developing for years. They find our website, read the information, become interested, and decide to write to us. The form confirms that their message has been sent, but we receive nothing.

The visitor waits for a reply and, as days or weeks pass, may conclude that we’re not interested in their collaboration, that we’re unprofessional, or that the project has been abandoned. Meanwhile, we don’t even know this person exists. Perhaps we’ve lost a research opportunity, a collaboration, a friendship, or an important proposal, and the most disturbing thing is that we have no way of knowing how many opportunities we’ve lost.

This is the difference between a visible failure and a silent one. If a website doesn’t load, it’s usually easy to suspect that something is wrong. But if a contact form stops delivering messages, we can carry on working as usual while communications quietly disappear.

There’s something particularly perverse about this kind of failure: the absence of messages can be interpreted as an absence of interest. Someone running a project may conclude that their initiative isn’t attracting enough attention, when in reality their communication system is broken. This is a case in which a technical defect could even distort our interpretation of reality.

## Aren’t There Professional Solutions?

Of course there are. There are transactional email services, plugins that store messages, monitoring tools, antispam systems, SMTP providers, and platforms specializing in contact forms. Some offer free versions, while others charge fees, often through subscriptions.

Not all of them are expensive, and there are free combinations that can work reasonably well. But configuring them, keeping them updated, protecting them against spam, and verifying that they continue to work all require effort. Adding external providers also introduces new dependencies: accounts, credentials, quotas, limits, pricing changes, and service policies.

Sometimes I find it astonishing that, just to receive a message from a website visitor, we have to administer an infrastructure that seems designed for a small telecommunications company.

The problem isn’t a lack of technical solutions. It’s that achieving reasonable reliability requires understanding and managing mechanisms that the owner of a website probably never intended to study.

## What Should a Contact Form Be Like?

I think we should start by abandoning one idea: that email must be the only place where a message exists.

My ideal contact form would save the message persistently on the website itself before confirming its reception, assigning it a unique identifier. That way, if email delivery failed, the message would still be available to the administrator. The visitor could keep a copy of their text and receive a reference identifying their communication.

The system would also clearly distinguish between the different stages of the operation. Informing someone that their message has been recorded on the website isn’t the same as reporting that an email notification has been requested or that the receiving server has accepted the email. A good interface should communicate only what it actually knows, rather than turning an intermediate result into a promise of delivery.

But there’s one measure I consider particularly important: periodically checking that the entire system works from beginning to end. It isn’t enough for the form to indicate that it has sent a message, or for WordPress to record that it has successfully executed a function. We need automated tests that reproduce the behavior of a real visitor, check that the message has been stored, and verify that notifications actually reach a test mailbox.

If any stage fails, the system should generate an alert through an independent channel. This introduces a new paradox: we need a communication system to tell us that our communication system has stopped working. And that second system can fail too. There’s no magic solution that eliminates every dependency, but we can design those dependencies so that a failure doesn’t go unnoticed and doesn’t simultaneously disable all the mechanisms intended to detect it.

The difference between checking components and checking results deserves particular attention. A system may report that all its programs are working correctly while failing to fulfill the purpose for which it was built. Internal tests may be necessary, but they aren’t always sufficient. To know whether a communication system works, at some point we have to check whether it actually communicates.

Of course, storing messages introduces additional responsibilities. If we retain personal information in WordPress, we need to restrict access, establish retention periods, protect backups, and prevent messages from being inadvertently copied into testing or maintenance environments. Nor should we forget that the database itself can fail, so the confirmation of receipt should only appear after verifying that the message has actually been saved.

The goal isn’t to achieve absolute reliability, something that’s difficult to guarantee, but to prevent an isolated failure from causing the irreversible loss of a communication and, above all, to prevent that loss from remaining hidden for months.

## My Favorite Solution: Don’t Put All Your Eggs in One Contact Form

Until that ideal system arrives, I think a contact page should offer several communication channels instead of forcing visitors to use a contact form exclusively.

Direct email has an enormous advantage: senders normally retain a copy of what they’ve written in their Sent folder. They can retrieve the content, check which address they wrote to, resend the message, or try again from another account.

Direct email also eliminates a considerable part of the technical chain we’ve just examined. We no longer need the contact form plugin to work, WordPress to execute an email function correctly, or the hosting provider to allow messages to be sent from the website. Naturally, we still depend on the email infrastructure of both sender and recipient, with all its authentication, reputation, and delivery problems, but at least we’ve removed several intermediate components.

There’s another advantage I find important: visitors use their own communication tool, which they know and control, instead of entrusting their message to a form whose internal workings they know nothing about and where they may have no way to retain evidence of what happened.

Social networks and messaging systems offer additional alternatives. They can also fail, filter messages, or hide them in message-request folders, but they don’t depend on exactly the same infrastructure as email sent from our web server. The key is to have sufficiently independent channels so that the failure of one doesn’t completely prevent communication.

And above all, it’s worth reminding visitors of something we tend to take for granted: if they don’t receive a reply, it doesn’t necessarily mean we don’t want to answer. We may never have received their message, so trying another channel would be advisable.

## One Final Reflection: The Illusion of Simplicity

There’s something philosophically interesting about all this. Modern computer systems are designed to conceal their complexity from us, and generally that’s a good thing, because nobody wants to learn about transport protocols, DNS records, or authentication policies every time they send a message.

In fact, simplifying the representation of a system is precisely one of the legitimate functions of an interface. We don’t need to understand every mechanism involved in an operation to use it. The problem arises when simplification doesn’t merely conceal complexity but also conceals uncertainty.

It’s one thing not to show users every internal process, and quite another to claim that a result has occurred when we have no evidence that it has. When an application tells us that an operation has been completed successfully, we tend to interpret this as meaning that the operation’s objective has been achieved. But as we’ve seen, the system may only be telling us that one of its components has finished its job.

In reality, there are different levels of knowledge concerning the state of a communication. We may know that we’ve recorded a message without knowing whether it has been sent, know that it has been sent without knowing whether it has been delivered, and know that it has been delivered without knowing whether anyone has read it. Each of these statements requires different evidence. Confusing them isn’t merely a technical problem but also an epistemological one: we’re claiming to know something that we actually don’t know.

And there’s a further consequence. The more we trust the apparent simplicity of a tool, the less reason we believe we have to check whether it works. Trust may end up reducing precisely the checks that would justify it. The most dangerous systems aren’t necessarily those that fail frequently, but those whose failures can remain invisible while we continue to trust them.

The contact form is, in this sense, a small metaphor for our relationship with technology. We depend on systems whose complexity we don’t understand, but also on simplified representations that tell us what’s happening. The question isn’t whether interfaces should reveal all that complexity, but whether they properly distinguish between what the system knows, what it assumes, and what it cannot verify.

That’s why I’ve decided to begin my contact page with a confession: I hate contact forms too. And if you’ve made it this far after unsuccessfully trying to send me a message, you probably now understand why.

If you want to contact me, use any of the available channels, and if I don’t reply, try another one. I may not be ignoring you. Perhaps one of those 74 little computer demons has simply got between us.
