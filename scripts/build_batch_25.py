import json

SLICE = json.load(open('/home/hatch/workspace/powershell-kb/data/api_slices/slice_25.json'))
META = {i['number']: i for i in SLICE}
BASE = 'https://github.com/PowerShell/PowerShell/issues/'

def src(author, assoc, maint, issue, comment_id=None):
    url = BASE + str(issue) + (('#issuecomment-' + str(comment_id)) if comment_id else '')
    return {'author': author, 'author_association': assoc, 'is_maintainer': maint, 'url': url}

def rec(rid, issue, typ, summary, detail, status, conf, conf_reason, sources):
    m = META[issue]
    return {
        'record_id': rid,
        'issue_number': issue,
        'issue_title': m['title'],
        'issue_url': m['url'],
        'type': typ,
        'summary': summary,
        'detail': detail,
        'status': status,
        'confidence': conf,
        'confidence_reason': conf_reason,
        'sources': sources,
        'labels': m.get('labels') or [],
        'closed_at': m.get('closed_at'),
        'timeline_fully_covered': True,
    }

R = []
# #25728 Remove-LocalGroup is a Windows-shipped module, not maintained in this repo
R.append(rec('PS-25728-1', 25728, 'answer',
    'Remove-LocalGroup is not maintained in the PowerShell/PowerShell repo because it ships with Windows; report such issues via the Feedback Hub.',
    'The Remove-LocalGroup cmdlet belongs to a module that ships with Windows, so it is not maintained in this repository. Follow the guidance in PowerShell/PowerShell discussion #24299 ("Can Windows/Non-Core PowerShell 5 bugs be reported here?") to determine the appropriate place to report an issue; for modules that ship with Windows, use the Feedback Hub application. If the behavior differs between Windows PowerShell 5.1 and PowerShell 7 when the module loads directly in PowerShell 7 (not via the Windows Compatibility Feature), that is worth elaborating in the report.',
    'not_planned', 'high',
    'Confirmed by contributor mklement0, who gave the routing guidance.',
    [src('mklement0', 'CONTRIBUTOR', False, 25728, 3040303135)]))

# #25735 $PSCmdlet.Stopping is false in finally
R.append(rec('PS-25735-1', 25735, 'design_decision',
    'By design, $PSCmdlet.Stopping reads False inside a finally block during Ctrl+C: the engine has to swap the stopping state in the finally temporarily in order to continue running script.',
    'The Engine WG discussed this (2026-07-27). The engine must temporarily swap the stopping state in the finally block so the script can continue running; while it would be ideal if the finally block could show the intent of stopping, it would be a difficult change to implement safely. The issue was closed as Resolution-By Design. Original report: in a pipeline, a binary cmdlet\'s StopProcessing sees Stopping=True, but a script function\'s finally block sees $PSCmdlet.Stopping as False.',
    'by_design', 'high',
    'Engine WG outcome relayed by contributor SeeminglyScience, the top WG voice in the corpus.',
    [src('SeeminglyScience', 'CONTRIBUTOR', False, 25735, 5095457659)]))
R.append(rec('PS-25735-2', 25735, 'workaround',
    'To detect that a script is stopping inside a finally block, track try/catch completion with flags: if neither the catch fired nor the try completed, the finally block is running because of a stop.',
    'SeeminglyScience offered this admittedly unwieldy workaround:\n```powershell\nfunction example {\n    $catchHit = $tryCompleted = $false\n    try {\n        sleep 5\n        # actual try content here\n        $tryCompleted = $true\n    } catch {\n        $catchHit = $true\n    } finally {\n        if (-not ($catchHit -or $tryCompleted)) {\n            [Console]::WriteLine("stopping")\n        }\n    }\n}\n```\nThe workaround was not confirmed as working by the reporter in-thread.',
    'workaround_available', 'medium',
    'Provided by contributor SeeminglyScience; the workaround was not verified by the reporter in-thread.',
    [src('SeeminglyScience', 'CONTRIBUTOR', False, 25735, 5095457659)]))

# #25736 Import-Csv -ReadCount (enhancement, duplicate of #11027)
R.append(rec('PS-25736-1', 25736, 'design_decision',
    'The Cmdlets WG decided the Import-Csv memory problem should be addressed by adding an -AsHashTable switch to ConvertFrom-Csv and Import-Csv (as in #11027), and closed this issue as a duplicate of #11027.',
    'The reporter wanted to read a large CSV incrementally to avoid running out of memory. The WG discussed it and concluded that the right way to address the memory issue due to PSNoteProperty and the garbage collector is to enable an -AsHashTable switch for both ConvertFrom-Csv and Import-Csv as described in #11027, and the WG reactivated that linked issue. Note that Import-Csv does stream through the pipeline, but streaming alone does not prevent running out of memory.',
    'known_limitation', 'high',
    'WG decision stated by maintainer SteveL-MSFT (MEMBER).',
    [src('SteveL-MSFT', 'MEMBER', True, 25736, 3553848661)]))
R.append(rec('PS-25736-2', 25736, 'workaround',
    'To process a large CSV without holding it all in memory, avoid Group-Object (which must hold all data to group); instead stream each row straight to its output file with Export-Csv -Append, and call [GC]::Collect() periodically if memory pressure remains.',
    'The reporter\'s original code collected everything with `Import-Csv | Group-Object ID -AsHashTable`, which requires all data in memory. MartinGC94 pointed out Group-Object defeats streaming. mklement0 suggested processing row by row, opening and closing each output file per object:\n```powershell\nImport-Csv .\\IMPORTANT_DATA.csv |\n  ForEach-Object {\n    $_ | Export-Csv -NoTypeInformation -UseQuotes Never -Append -LiteralPath ".\\$($_.Id).csv"\n  }\n```\nIf memory still runs out, call `[GC]::Collect(); [GC]::WaitForPendingFinalizers()` after every N objects. iRon7 additionally suggested a steppable pipeline to stream results into multiple output pipelines.',
    'workaround_available', 'high',
    'Workaround detailed by contributor mklement0, consistent with contributor MartinGC94\'s pipeline guidance.',
    [src('mklement0', 'CONTRIBUTOR', False, 25736, 3046112774),
     src('MartinGC94', 'CONTRIBUTOR', False, 25736, 3046088596)]))

# #25738 Get-Command * misses properties
R.append(rec('PS-25738-1', 25738, 'root_cause',
    'Get-Command with a wildcard does not trigger module autoloading, so commands from not-yet-loaded modules only expose the properties derivable from the module manifest (e.g. ScriptBlock is empty); a literal name match does trigger autoloading and populates all properties.',
    'Repro: in a fresh session, `Get-Command * | Where-Object Name -eq Copy-ObjectGraph` returns an object whose .ScriptBlock is empty, while `Get-Command Copy-ObjectGraph` populates it; after the literal lookup, the wildcard form also works. mklement0 explained this is presumably for performance: matching commands from not-yet-autoloaded modules via a wildcard does not trigger autoloading. The reporter closed the issue himself, noting the limitation is now documented (MicrosoftDocs/PowerShell-Docs PR #12298) and assuming it will not be fixed.',
    'known_limitation', 'high',
    'Root cause explained by contributor mklement0 and confirmed by the reporter, who closed the issue himself.',
    [src('mklement0', 'CONTRIBUTOR', False, 25738, 3048547416),
     src('iRon7', 'NONE', False, 25738, 3204625458)]))
R.append(rec('PS-25738-2', 25738, 'workaround',
    'If Get-Command returns a command with missing properties, use the literal name (Get-Command <Name>) or run Import-Module * first to force autoloading.',
    'The reporter confirmed that `Import-Module *` works around the issue: once the module is loaded, the wildcard form returns fully populated command objects.',
    'workaround_available', 'high',
    'Workaround confirmed by the reporter iRon7 in-thread.',
    [src('iRon7', 'NONE', False, 25738, 3048594447)]))

# #25739 -Verbose not passed across module boundaries
R.append(rec('PS-25739-1', 25739, 'root_cause',
    'The common -Verbose switch is translated into a function-local $VerbosePreference variable set to Continue, and preference variables are not honored across module boundaries, so -Verbose does not propagate to functions in another module (unlike setting $VerbosePreference directly).',
    'Repro: module A defines Foo (calls Bar in the same module and Another in another module); `Foo -Verbose` shows verbose output from Foo and Bar but not from Another, while setting $VerbosePreference = Continue before calling Foo shows all three. mklement0 identified the real duplicate as #4568 (also linked from #12516). The reporter agreed #12516 is similar. This is by (problematic) design.',
    'by_design', 'high',
    'Root cause explained by contributor mklement0.',
    [src('mklement0', 'CONTRIBUTOR', False, 25739, 3049735830)]))

# #25741 continuation prompt (enhancement)
R.append(rec('PS-25741-1', 25741, 'workaround',
    'To emit OSC 133 shell-integration sequences for the PSReadLine continuation prompt, use Set-PSReadLineOption -ContinuationPrompt with the escape sequence; no new prompt function or $IsContinuationPrompt variable is needed.',
    'The reporter wanted kitty shell integration, which requires an OSC 133 escape code on the PS2/continuation prompt. mklement0 suggested:\n```powershell\nSet-PSReadLineOption -ContinuationPrompt "`e]133;A;k=s`e\\..." \n```\nThe reporter confirmed "Yes it does!" and closed the issue. The OSC 133 sequence is emitted in addition to the visible continuation character (default `>`).',
    'workaround_available', 'high',
    'Workaround suggested by contributor mklement0 and explicitly confirmed by the reporter, who closed the issue.',
    [src('mklement0', 'CONTRIBUTOR', False, 25741, 3050481684),
     src('adam-c-anderson', 'NONE', False, 25741, 3052489456)]))

# #25742 trap scoping (enhancement, Resolution-Answered)
R.append(rec('PS-25742-1', 25742, 'design_decision',
    'trap is scoped to compilation units by design: a trap defined interactively only applies to that one command line (one compilation unit), and a global or dot-sourcable trap would be a large breaking change with performance costs, so it is not planned.',
    'SeeminglyScience explained that a trap can be defined at the command line and works exactly as in a script, but only within its own compilation unit; the same compilation-unit scoping applies to dot-sourced scripts. Making a trap propagate globally would still be a large breaking change and resource-heavy, and if it only sometimes propagated it would be significantly harder to understand. The reporter\'s follow-up idea of a new "include" concept that runs before compilation would be a large language change requiring a detailed RFC; language additions have a much higher bar for impact than other changes. Design decisions are typically not included in documentation, which the reporter found confusing.',
    'by_design', 'high',
    'Design explanation given by contributor SeeminglyScience and acknowledged by the reporter, who thanked him.',
    [src('SeeminglyScience', 'CONTRIBUTOR', False, 25742, 3053523445),
     src('SeeminglyScience', 'CONTRIBUTOR', False, 25742, 3079029638)]))
R.append(rec('PS-25742-2', 25742, 'workaround',
    'A trap can be used interactively by defining it together with the throwing command on one command line, using Shift+Enter to enter multiple lines without invoking.',
    'Example from SeeminglyScience:\n```powershell\ntrap { Write-Host trapped } throw \'exception\'\n```\nThe reporter agreed this is technically possible, while noting he does not consider it useful from a user perspective because it only applies per command.',
    'workaround_available', 'high',
    'Workaround given by contributor SeeminglyScience and acknowledged as technically working by the reporter.',
    [src('SeeminglyScience', 'CONTRIBUTOR', False, 25742, 3053523445),
     src('boernsen-development', 'NONE', False, 25742, 3078260964)]))

# #25744 New-Item symlink with brackets in name
R.append(rec('PS-25744-1', 25744, 'root_cause',
    'New-Item -ItemType SymbolicLink fails for target paths containing brackets because the target path is wildcard-expanded instead of treated literally; the fix is PR #25186 (duplicate of #13136), expected in the next 7.6.0 preview, not backported to 7.5.x.',
    'Repro on 7.5.2: `New-Item -ItemType SymbolicLink -Path "a[b].txt" -Target "a\\a[b].txt"` fails with "Cannot find path \'a\\a[b].txt\' because it does not exist", even though `Test-Path -LiteralPath "a\\a[b].txt"` returns True. mklement0 identified the best duplicate as #13136 and noted PR #25186 fixed the problem, but the fix had not landed yet: it was not slated for backporting to v7.5.x, and 7.6.0-preview.4 predates the PR, so it should land in the next preview version, presumably v7.6.0-preview.5.',
    'resolved', 'high',
    'Duplicate target and fixing PR identified by contributor mklement0.',
    [src('mklement0', 'CONTRIBUTOR', False, 25744, 3054119064)]))

# #25749 upgrade command in new-version message (enhancement)
R.append(rec('PS-25749-1', 25749, 'design_decision',
    'The "new PowerShell release available" message cannot include an upgrade command such as winget upgrade, because PowerShell can be installed in many different ways on many platforms and does not know how it was installed.',
    'The reporter suggested adding e.g. `winget upgrade --id Microsoft.PowerShell` to the startup update notice. mklement0 explained it is not feasible: given the multitude of ways PowerShell can be installed, including on platforms other than Windows, PowerShell itself does not necessarily know how it was installed, and recording that would require a coordinated effort across all installers to communicate it in a standardized fashion — and even then manual installations (downloads and archive extractions) would not be covered. The reporter accepted the explanation and closed the issue.',
    'not_planned', 'high',
    'Explanation given by contributor mklement0 and accepted by the reporter, who closed the issue.',
    [src('mklement0', 'CONTRIBUTOR', False, 25749, 3064105616),
     src('edheyl', 'NONE', False, 25749, 3064180176)]))

# #25751 Slack MatterBridge
R.append(rec('PS-25751-1', 25751, 'answer',
    'The PowerShell Slack/Discord bridge (aka.ms/PSSlack) was down because its MatterBridge instance had been broken for months; the workspace owner rebuilt it from a fork and the Slack bridge is back up, so both sides are a single chat again.',
    'The MatterBridge instance connecting Slack and Discord/IRC had been down for several months, and upstream MatterBridge itself was not getting updates, so the breakage was unlikely to be fixed upstream. Jaykul, the workspace owner, first said he would prioritize fixing the bridge (mentioning forks that supposedly fixed it and a long-standing plan to switch to a Matrix bridge), and on 2025-09-21 reported back that he had put together a working version of matterbridge (github.com/poshcode/matterbridge) and got the Slack bridge back up.',
    'resolved', 'high',
    'Confirmed by contributor Jaykul, the workspace owner, who fixed the bridge and reported back.',
    [src('Jaykul', 'CONTRIBUTOR', False, 25751, 3065634850),
     src('Jaykul', 'CONTRIBUTOR', False, 25751, 3315990380)]))

# #25752 Out-GridView filtering (duplicate of #24749)
R.append(rec('PS-25752-1', 25752, 'root_cause',
    'Out-GridView filtering via the Filter textbox is broken in 7.5.x (a regression from 7.4); it was fixed in PR #25497 and planned for the next 7.5 servicing release (7.5.3).',
    'Repro: `ls | Out-GridView` — typing in the Filter textbox produces no filtering. The reporter noted it worked until the last 7.4 build. SeeminglyScience confirmed it is also reported in the linked issue (#24749) and that it was fixed in #25497, planned to be included in the next servicing release. See also #24749 and #25841 for the related Enter-key hang/close quirks, which the fix may not cover.',
    'resolved', 'high',
    'Fix and release plan stated by contributor SeeminglyScience.',
    [src('SeeminglyScience', 'CONTRIBUTOR', False, 25752, 3075174234)]))

# #25754 New-TemporaryDirectory (enhancement)
R.append(rec('PS-25754-1', 25754, 'design_decision',
    'The Cmdlets WG agrees a New-TemporaryDirectory cmdlet is a worthwhile addition and recommends creating it following the pattern of New-TemporaryFile, because users in Constrained/Restricted/No Language Mode cannot use [System.IO] to create temporary directories.',
    'Currently the only built-in way to create a temporary item without [System.IO] is New-TemporaryFile, so users in CLM/RLM/NLM must use the counter-intuitive `New-TemporaryFile | % { rm $_; ni $_ -ItemType Directory }`. Earlier issue #3442 had offloaded temporary-path support to dotnet/[System.IO], which does not work in constrained language modes. The WG discussed the idea and agreed it is worthwhile; the recommended proposal is a cmdlet called New-TemporaryDirectory following the pattern of New-TemporaryFile. (The issue was later closed for no activity; no implementation was confirmed in-thread.)',
    'known_limitation', 'high',
    'WG outcome stated by maintainer jdhitsolutions (COLLABORATOR).',
    [src('jdhitsolutions', 'COLLABORATOR', True, 25754, 3553880289)]))
R.append(rec('PS-25754-2', 25754, 'workaround',
    'In Constrained Language Mode, create a temporary directory with New-TemporaryFile, delete the file, then create a directory at the same path: New-TemporaryFile | % { rm $_; ni $_ -ItemType Directory }.',
    'This workaround was given in the issue body itself; no commenter in-thread confirmed using it, and the WG-endorsed direction is a future New-TemporaryDirectory cmdlet instead.',
    'workaround_available', 'low',
    'Workaround stated only in the issue body by a NONE-association reporter; no in-thread confirmation.',
    [src('anonhostpi', 'NONE', False, 25754, None)]))

# #25755 Azure Capacity Reservation cmdlets (enhancement, external)
R.append(rec('PS-25755-1', 25755, 'design_decision',
    'Azure PowerShell modules (e.g. the Az cmdlets for Capacity Reservation) are not maintained in the PowerShell/PowerShell repo; such requests belong in Azure/azure-powershell.',
    'The request asked for reservationType/scheduleProfile support in New-AzCapacityReservationGroup / New-AzCapacityReservation. mklement0 noted the Azure modules are not maintained in this repository and suggested posting at github.com/Azure/azure-powershell, also pointing to discussion #24299 for guidance on where to report issues. (Recorded as a design_decision because the enhancement-type restriction excludes answer records; the substance is repo-scope routing.)',
    'not_planned', 'high',
    'Routing stated by contributor mklement0.',
    [src('mklement0', 'CONTRIBUTOR', False, 25755, 3071292910)]))

# #25761 New-VHD -SizeBytes alignment
R.append(rec('PS-25761-1', 25761, 'answer',
    'New-VHD fails with "The parameter is incorrect (0x80070057)" when -SizeBytes is not aligned: the size must be a multiple of 1KB (aligned to the block size / a power of 2); aligning the value (e.g. to 4096) makes the cmdlet work.',
    'The reporter passed -SizeBytes 2000000000 and got "Failed to create the virtual hard disk ... The parameter is incorrect. (0x80070057)", while 2GB worked. iSazonov (maintainer) diagnosed that the number should most likely be a multiple of 1KB or match the block size, and noted the cmdlet itself is not in this repo (Hyper-V module, external). The reporter confirmed: after aligning the passed value to 4096, the cmdlet started to work. Note: `2gb` in PowerShell equals 2147483648, not 2000000000.',
    'resolved', 'high',
    'Diagnosed by maintainer iSazonov and confirmed fixed by the reporter after aligning the value.',
    [src('iSazonov', 'COLLABORATOR', True, 25761, 3082317653),
     src('Nova-Logic', 'NONE', False, 25761, 3083172106)]))

# #25765 WG membership request
R.append(rec('PS-25765-1', 25765, 'answer',
    'To join a PowerShell Working Group, applicants are expected to already demonstrate community standing — talks/conference presentations, blog posts, published modules, user-group activity — because WG members represent parts of the community; this application was declined for now pending more visible engagement.',
    'The Cmdlets WG (TobiasPSP) asked the applicant for examples of talks, conference contributions, blog posts, published modules, or other advanced PowerShell-specific content, explaining that WG members represent parts of the community and act on their behalf. kilasuit relayed the WG decision: the group thanked the applicant but felt it needed to see more engagement first, and listed what would help future suitability — commenting on issues/PRs (especially WG-Cmdlets), raising issues, opening discussions, publishing blogs/presentations/repos/scripts/modules/videos, completing Microsoft Learn courses, and engaging with user groups, conferences, forums, and the Discord/Slack community. The applicant asked for 10 more days to provide feedback, after the decision.',
    'not_planned', 'high',
    'WG criteria and decision stated by maintainers TobiasPSP and kilasuit (both COLLABORATOR).',
    [src('TobiasPSP', 'COLLABORATOR', True, 25765, 3207055234),
     src('kilasuit', 'COLLABORATOR', True, 25765, 3413924667)]))

# #25769 Clear-Variable * errors
R.append(rec('PS-25769-1', 25769, 'design_decision',
    'Clear-Variable trying (and failing) to clear read-only/constant and type-constrained variables such as $true, $false, $Error and $PSStyle is by design: if a variable is protected by a type constraint or other attribute, an exception is expected, like Remove-Item failing on files with improper permissions.',
    'The Cmdlets WG discussed this and concluded the general behavior of Clear-Variable is by design and has been this way since PowerShell started. Adding new features to identify and manage user-defined variables seems useful to the WG and should be submitted as a new issue. Note the related #25782 bug (Clear-Variable without -Scope creating a local $null copy) and #4394 (no reliable way to distinguish user-defined from automatic variables).',
    'by_design', 'high',
    'WG decision stated by maintainer TobiasPSP (COLLABORATOR).',
    [src('TobiasPSP', 'COLLABORATOR', True, 25769, 3492597580)]))
R.append(rec('PS-25769-2', 25769, 'root_cause',
    'Clear-Variable * fails on many variables because clearing implicitly assigns $null, and built-in *Preference variables (and any variable with a type constraint or validation attribute) cannot be assigned $null.',
    'mklement0 explained that all built-in *Preference variables, if defined, prevent having their values reset to $null, and custom variables can be affected too (e.g. `[ValidateNotNull()] $foo = 42; Clear-Variable foo` errors). The underlying cause is an (implied) type constraint: `$null` cannot be assigned to an [enum]-derived type such as [System.Management.Automation.ConfirmImpact] or to a [datetime]-typed variable. MartinGC94 added that Clear-Variable also does not remove type constraints/attributes — only the value — so a variable that had an object[] constraint keeps it after clearing.',
    'by_design', 'high',
    'Root cause explained by contributor mklement0, corroborated by contributor MartinGC94.',
    [src('mklement0', 'CONTRIBUTOR', False, 25769, 3103630513),
     src('MartinGC94', 'CONTRIBUTOR', False, 25769, 3105129002)]))
R.append(rec('PS-25769-3', 25769, 'workaround',
    'To clear all user variables without tripping over protected ones, silence the errors with Clear-Variable * -Scope 0 -ErrorAction Ignore; -Scope 0 is also advisable to avoid the #25782 bug.',
    'mklement0 proposed this pragmatic but suboptimal solution for targeting only user-defined variables, since there is currently no reliable way to programmatically distinguish user-defined from automatic/well-known ones (see #4394). He also noted ReadOnly variables (as opposed to Constant ones) can generally be cleared with -Force. Removing attributes to make clearing succeed was discussed but would be a breaking change, and would be undesirable for the built-in preference variables, which should stay type-constrained.',
    'workaround_available', 'high',
    'Workaround given by contributor mklement0.',
    [src('mklement0', 'CONTRIBUTOR', False, 25769, 3120615885),
     src('mklement0', 'CONTRIBUTOR', False, 25769, 3100265202)]))

# #25773 Remove-Item progress bar persists
R.append(rec('PS-25773-1', 25773, 'workaround',
    'If the Remove-Item progress bar stays visible after the command finishes, set $ProgressPreference to SilentlyContinue before running Remove-Item.',
    'The reporter gave a repro (removing ~300 files across directories) in which the progress bar remains visible below subsequent output, frozen on "Removed 1 of N files", and noted the issue is nondeterministic and timing-dependent. The reporter himself closed the issue as the same as #25249 (and noted #23875 also mentions stuck progress bars, and #24575/#3366 are superficially similar). The $ProgressPreference workaround was stated in the issue body and was not confirmed by anyone in-thread; a later commenter (fmuecke) reported still having the issue in PowerShell 7.5.5.0.',
    'workaround_available', 'low',
    'Workaround stated only by the reporter in the issue body; unverified in-thread, and the bug was later reported still present in 7.5.5.0.',
    [src('dhmjhu', 'NONE', False, 25773, None)]))

# #25775 crash on start without network
R.append(rec('PS-25775-1', 25775, 'answer',
    'PowerShell crashing on startup with no network is caused by an old WinGet command-not-found feedback provider (installed by PowerToys) whose WarmUp throws CatalogConnectException; update that module, or report it at microsoft/winget-command-not-found.',
    'The crash stack shows Microsoft.WinGet.CommandNotFound.WinGetCommandNotFoundFeedbackPredictor.WarmUp() throwing CatalogConnectException ("An error occurred while connecting to the catalog") when there is no network, killing the pwsh process (exit code 0xe0434352). SeeminglyScience identified it as an old issue in the winget command-not-found feedback provider, generally installed by PowerToys, and said updating the module should resolve it, referencing microsoft/winget-command-not-found#7.',
    'resolved', 'high',
    'Root cause identified by contributor SeeminglyScience.',
    [src('SeeminglyScience', 'CONTRIBUTOR', False, 25775, 3114177896)]))

# #25778 SSH runspace creation fails
R.append(rec('PS-25778-1', 25778, 'root_cause',
    'RunspaceFactory.CreateRunspace(SshConnectionInfo) fails with Win32Exception "No such file or directory" because SSHConnectionInfo could not locate the ssh executable; PR #25780 adds fallback logic to check ssh in PATH.',
    'The reporter\'s C# code calling RunspaceFactory.CreateRunspace with an SSHConnectionInfo threw PSRemotingDataStructureException wrapping Win32Exception (2) "No such file or directory" at SSHConnectionInfo.CreateProcess. This was previously reported in #15641 without a fix. jborean93 opened PR #25780, which adds fallback logic to check `ssh` in the PATH for this scenario. The reporter tested the PR and said "it seems it started to work", and would do a bit more testing.',
    'resolved', 'high',
    'Fix PR opened by maintainer jborean93 (COLLABORATOR) and tested as working by the reporter.',
    [src('jborean93', 'COLLABORATOR', True, 25778, 3114846536),
     src('Nova-Logic', 'NONE', False, 25778, 3119071598)]))

# #25781 Application Insights dependency
R.append(rec('PS-25781-1', 25781, 'design_decision',
    'System.Management.Automation depends on Microsoft.ApplicationInsights by design because PowerShell uses it for telemetry (Telemetry.cs); the dependency will not be removed, and startup telemetry is only collected when the pwsh executable starts, not when the engine is embedded in another host.',
    'kilasuit (maintainer) explained that the Application Insights reference is in the System.Management.Automation csproj because it is used in src/System.Management.Automation/utils/Telemetry.cs, which is why the DLL is included when you reference System.Management.Automation, and that he feels confident the decision will not change; see about_Telemetry for details. The reporter pushed back that this still does not explain why the DLL appears as a dependency of a binary module project, and was dissatisfied with the closure — that dissent is unresolved in-thread. The suggested alternative is to fork PowerShell and publish a custom System.Management.Automation with Application Insights ripped out.',
    'by_design', 'high',
    'Design decision stated by maintainer kilasuit (COLLABORATOR); the reporter\'s dissent is noted in the detail.',
    [src('kilasuit', 'COLLABORATOR', True, 25781, 3133497861)]))

# #25782 Clear-Variable without -Scope creates local $null copy
R.append(rec('PS-25782-1', 25782, 'root_cause',
    'Clear-Variable without -Scope creates a local $null-valued copy of a parent-scope-only variable because, with no scope specified, it sets the variable to null to clear it, and setting a variable has the side effect of creating it.',
    'Repro: `$someRandoVar = \'foo\'` in the parent scope, then inside `& { }`, `Clear-Variable someRandoVar` leaves a local $someRandoVar with value $null. SteveL-MSFT located the code (src/Microsoft.PowerShell.Commands.Utility/commands/utility/Var.cs L1398-L1412): if no scope is specified it sets the variable to null (to clear it), which creates the variable. TobiasPSP added that Clear-Variable looks the variable up upstream but clears (or attempts to clear) it in the local scope. The behavior also reproduces in Windows PowerShell.',
    'known_limitation', 'high',
    'Root cause identified by maintainer SteveL-MSFT (MEMBER).',
    [src('SteveL-MSFT', 'MEMBER', True, 25782, 3249907840)]))
R.append(rec('PS-25782-2', 25782, 'design_decision',
    'The Cmdlets WG declined to fix Clear-Variable creating a local variable when no -Scope is given, because changing it would be too big a breaking change given how old the bug is and that scripts may rely on Clear-Variable not erroring when the variable does not exist in the current scope.',
    'SteveL-MSFT relayed the WG discussion: ideally Clear-Variable should behave like the other variable cmdlets and return an error if the variable does not exist in the current scope, but every option discussed was a breaking change that would not be acceptable, and the current behavior is an edge case, so the WG agreed to make no change. The issue was closed as Resolution-Declined.',
    'known_limitation', 'high',
    'WG decision stated by maintainer SteveL-MSFT (MEMBER).',
    [src('SteveL-MSFT', 'MEMBER', True, 25782, 3249960805)]))
R.append(rec('PS-25782-3', 25782, 'workaround',
    'To avoid Clear-Variable creating a spurious local variable, always pass an explicit scope, e.g. Clear-Variable -Scope 0 <name>.',
    'TobiasPSP confirmed that when you run `Clear-Variable -Scope 0 ...`, all is fine; the erroneous behavior only occurs when no scope is specified and the variable exists only in a parent scope. mklement0 also recommended `-Scope 0` in #25769 for the same reason.',
    'workaround_available', 'high',
    'Workaround stated by maintainer TobiasPSP (COLLABORATOR).',
    [src('TobiasPSP', 'COLLABORATOR', True, 25782, 3207312823)]))

# #25784 commands hang (profile / oh-my-posh)
R.append(rec('PS-25784-1', 25784, 'troubleshooting',
    'If PowerShell 7.5.2 commands appear to start but never execute, test with pwsh -NoProfile: a broken profile (here, oh-my-posh) is the likely cause.',
    'The reporter\'s commands (e.g. Get-InstalledModule) started under trace logging and then hung with no error, even after reinstalling. jhoneill suggested running with -NoProfile, which worked; the reporter then found the profile was the problem ("Yeah, using oh my posh. Looks like it") and closed the issue. Note the -NoProfile run also showed a different $profile path (WindowsPowerShell vs PowerShell documents folder).',
    'resolved', 'high',
    'Diagnosis suggested by jhoneill and confirmed by the reporter, who identified oh-my-posh and closed the issue.',
    [src('jhoneill', 'NONE', False, 25784, 3124668490),
     src('jaliyaudagedara', 'NONE', False, 25784, 3128360119)]))

# #25790 7.5.2 Debian packages missing
R.append(rec('PS-25790-1', 25790, 'root_cause',
    'The PowerShell 7.5.2 deb packages were missing from packages.microsoft.com because the Linux packages were not published due to a release-pipeline issue; the packages were uploaded on 2025-08-25.',
    'Users reported that the 7.5.2 debs were missing for Debian (and Ubuntu 24.04, which only has libicu76 while the package lists older libicu versions). daxian-dbw apologized for the delay, explained that for some reason the Linux packages were not published to packages.microsoft.com and that it would be fixed first thing the next week, then confirmed on 2025-08-25 that the 7.5.2 package had been uploaded. Same root cause as #25794 (RHEL) and #25860 (Debian/Ubuntu).',
    'resolved', 'high',
    'Root cause and fix confirmed by maintainer daxian-dbw (MEMBER).',
    [src('daxian-dbw', 'MEMBER', True, 25790, 3215926817),
     src('daxian-dbw', 'MEMBER', True, 25790, 3221489219)]))

# #25791 emoji string parse error (UTF-8 without BOM in PS 5.1)
R.append(rec('PS-25791-1', 25791, 'answer',
    'A script containing an emoji (or other non-ASCII) that fails in Windows PowerShell 5.1 with "The string is missing the terminator" was saved as UTF-8 without BOM: Windows PowerShell interprets BOM-less files as ANSI by default, so always save scripts as UTF-8 with BOM if they must run in Windows PowerShell; PowerShell 7 defaults to BOM-less UTF-8.',
    'The reporter\'s script with a clipboard emoji in a Write-Host string threw a parser error in PS 5.1. Northman-de diagnosed that the file was saved as UTF-8 without BOM and that only PS 5.1 (not PS 7 or VS Code) chokes on it; the fix is "save with encoding" -> "UTF-8 with BOM" in VS Code. mklement0 confirmed: Windows PowerShell interprets BOM-less files as ANSI by default, while PowerShell 7 consistently defaults to BOM-less UTF-8; for PS7-only scripts BOM-less UTF-8 is sufficient, and Windows PowerShell only supports UTF-8 with BOM via cmdlet -Encoding parameters (e.g. Export-Csv), while PS7 offers -Encoding utf8BOM as an opt-in. Caveat raised by 237dmitry: a system can be configured to use UTF-8 system-wide (code page 65001), but mklement0 warned that has far-reaching consequences and can break existing applications and scripts. Note: this repo is for PowerShell 7 only; Windows PowerShell issues belong in the Feedback Hub, and Windows PowerShell 5.1 is no longer actively developed.',
    'resolved', 'high',
    'Diagnosed by Northman-de and confirmed/explained by contributor mklement0.',
    [src('Northman-de', 'NONE', False, 25791, 3132957272),
     src('mklement0', 'CONTRIBUTOR', False, 25791, 3133184291)]))

# #25793 CimCmdlets not found in published .NET app
R.append(rec('PS-25793-1', 25793, 'root_cause',
    'A published .NET app using Microsoft.PowerShell.SDK fails to load CimCmdlets because the SDK\'s built-in modules are not on PSModulePath after publish: the module manifests live under runtimes/<rid>/lib/<tfm>/Modules in the NuGet package, and a single-file publish does not expose them the way the IDE run does.',
    'The reporter\'s app worked in Visual Studio but failed after publish with "Cannot find the built-in module \'CimCmdlets\' that is compatible with the \'Core\' edition". fMichaleczek explained the modules are under the package\'s runtimes folder, that CopyLocalLockFileAssemblies helps for DLLs but maybe not for ContentFiles (where module manifests live), and that changing PSModulePath alone does not resolve it because the psd1 files are not located where the DLLs are in publish mode; he also pointed to the pwsh project (powershell-win-core.csproj) and its RuntimeIdentifiers, and noted that with single-file publishing all DLLs are in memory so the manifest may need AssemblyName instead of AssemblyFile. The reporter fixed the non-single-file case by removing the `-r win-x64` publish argument and adding <RuntimeIdentifiers>win-x86;win-x64</RuntimeIdentifiers> plus net9.0-windows as target framework.',
    'known_limitation', 'high',
    'Root cause explained by contributor fMichaleczek.',
    [src('fMichaleczek', 'CONTRIBUTOR', False, 25793, 3135537659),
     src('fMichaleczek', 'CONTRIBUTOR', False, 25793, 3136435054)]))
R.append(rec('PS-25793-2', 25793, 'troubleshooting',
    'For a single-file published .NET app hosting PowerShell, set PSModulePath at startup to include the extracted bundle\'s Modules folder (runtimes/win/lib/net9.0/Modules under the bundle extract location) plus the Windows PowerShell modules path.',
    'The reporter\'s final solution adds a SetPowershellModulePath method that builds PSModulePath from the existing value, %WINDIR%\\system32\\WindowsPowerShell\\v1.0\\Modules, and the bundle extract location\'s runtimes\\win\\lib\\net9.0\\Modules folder (locating the bundle via the entry/executing assembly location), and sets it via Environment.SetEnvironmentVariable before creating the runspace pool. Another user (TarunSaviynt) later confirmed the solution helped them migrating to .NET 8.',
    'resolved', 'high',
    'Solution posted by the reporter MacKey-255 and later confirmed helpful by another user; the approach was guided by contributor fMichaleczek.',
    [src('MacKey-255', 'NONE', False, 25793, 3139017592),
     src('fMichaleczek', 'CONTRIBUTOR', False, 25793, 3136062981)]))

# #25794 7.5.2 not available for RHEL
R.append(rec('PS-25794-1', 25794, 'root_cause',
    'PowerShell 7.5.2 was not available for RHEL/Fedora because the Linux packages were not published to packages.microsoft.com; the 7.5.2 package was uploaded on 2025-08-25.',
    'The reporter on Fedora 42 saw the "new stable release v7.5.2 available" notice but `sudo dnf update powershell` found nothing, and the RHEL 9 prod directory listing showed only powershell-7.5.1. daxian-dbw explained the Linux packages were not published to packages.microsoft.com and would be fixed first thing the next week, then confirmed the 7.5.2 package had been uploaded. Same root cause as #25790 (Debian) and #25860 (Debian/Ubuntu).',
    'resolved', 'high',
    'Root cause and fix confirmed by maintainer daxian-dbw (MEMBER).',
    [src('daxian-dbw', 'MEMBER', True, 25794, 3215926863),
     src('daxian-dbw', 'MEMBER', True, 25794, 3221487492)]))

# #25818 Test-NetConnection PingSucceeded
R.append(rec('PS-25818-1', 25818, 'answer',
    'Test-NetConnection -Port skips the ICMP ping when the TCP test succeeds, so PingSucceeded stays False even though no ping was attempted; if the TCP test fails, the ICMP test does run and PingSucceeded is reliable. Test-NetConnection comes from the Windows NetTCPIP module, not PowerShell, so behavior complaints belong in the Windows Feedback Hub.',
    'When `Test-NetConnection -ComputerName 8.8.8.8 -Port 53` succeeds, the output shows TcpTestSucceeded True and no PingSucceeded property, but `$result.PingSucceeded` is False. kasini3000 reproduced it on 7.5.2 and 7.6.0-preview.4 and noted the inconsistency (port closed -> ICMP is tested; port open -> ICMP skipped). realslacker argued PingSucceeded should be null unless the ping was performed. SteveL-MSFT (maintainer) closed the loop: the cmdlet is from the NetTCPIP module, part of Windows and not serviced by this repo, so concerns should go through the Windows Feedback Tool.',
    'not_planned', 'high',
    'Behavior confirmed by reproducers in-thread; external-module routing stated by maintainer SteveL-MSFT (MEMBER).',
    [src('SteveL-MSFT', 'MEMBER', True, 25818, 3492554405),
     src('QyhOfficial', 'NONE', False, 25818, None)]))

# #25820 Export-Csv -Append vs -NoHeader
R.append(rec('PS-25820-1', 25820, 'design_decision',
    'The Cmdlets WG decided Export-Csv -Append and -NoHeader should be mutually exclusive: -NoHeader was originally added for creating a CSV, so the -Append use case never worked, and -Force suppresses the error without performing the expected operation.',
    'When the target file does not exist yet or is empty, `Export-Csv -Append -NoHeader` creates a file without a header row, and subsequent calls targeting the same file fail ("Cannot append CSV content ... The appended object does not have a property that corresponds to the following column"). The WG discussed it and agreed to make -Append and -NoHeader mutually exclusive. The alternative considered was to quietly ignore -NoHeader when combined with -Append if the target file does not exist or is empty.',
    'known_limitation', 'high',
    'WG decision stated by maintainer SteveL-MSFT (MEMBER).',
    [src('SteveL-MSFT', 'MEMBER', True, 25820, 3207259424)]))
R.append(rec('PS-25820-2', 25820, 'workaround',
    'To append CSV rows without a header, use ConvertTo-Csv -NoHeader piped to Set-Content -Append instead of Export-Csv -Append -NoHeader.',
    'Suggested by SteveL-MSFT as the workaround for the -Append/-NoHeader combination, which the WG decided should be mutually exclusive.',
    'workaround_available', 'high',
    'Workaround given by maintainer SteveL-MSFT (MEMBER).',
    [src('SteveL-MSFT', 'MEMBER', True, 25820, 3207259424)]))

# #25825 PSReadLine completion scrolling (BufferHeight)
R.append(rec('PS-25825-1', 25825, 'answer',
    '[console]::BufferHeight does not change the buffer of Windows Terminal, and setting it (e.g. to 9001) confuses PSReadLine about the real buffer size, breaking Ctrl+Space completion after scrolling; configure Windows Terminal HistorySize instead.',
    'The reporter\'s Ctrl+Space completion malfunctioned (the text scrolled down for each highlighted selection) after the window had scrolled, and bisected it to `[console]::BufferHeight=9001` in the profile (a value carried over from conhost Layout settings). daxian-dbw explained that BufferHeight=9001 does not change the buffer of Windows Terminal (it works as expected in conhost), and worse, it confuses PSReadLine on the real size of the buffer because the static BufferHeight property persists the value even though it does nothing. For Windows Terminal, configure the WT HistorySize setting instead; the real buffer size is always the same as the window size. The same issue was discussed in PowerShell/PSReadLine#4875.',
    'resolved', 'high',
    'Explained by maintainer daxian-dbw (MEMBER); the reporter found the BufferHeight setting himself.',
    [src('daxian-dbw', 'MEMBER', True, 25825, 3215855280),
     src('mrenton999', 'NONE', False, 25825, 3160758506)]))

# #25826 Stop/Restart-Computer desktop session integration (enhancement)
R.append(rec('PS-25826-1', 25826, 'design_decision',
    'The Cmdlets WG declined to integrate desktop-environment session-discard APIs (GNOME/KDE logout) into Stop-Computer/Restart-Computer: these legacy cmdlets focus on basic functionality only, and OS-specific implementations are left to the community (e.g. as proxy functions).',
    'The reporter proposed using gnome-session-quit --shutdown/--reboot on GNOME and org.kde.Shutdown logoutAndReboot/logoutAndShutdown on KDE instead of systemctl poweroff/reboot, so the desktop session is cleanly logged out. The Cmdlets WG discussed it and concluded that with many different operating systems, these cmdlets focus on basic functionality only since it is not feasible to support all the different OS specifics, and that this is an opportunity for the community to provide more OS-specific implementations, e.g. as a proxy function. The issue was closed as Resolution-Declined.',
    'not_planned', 'high',
    'WG decision stated by maintainer TobiasPSP (COLLABORATOR).',
    [src('TobiasPSP', 'COLLABORATOR', True, 25826, 3607993567)]))

# #25833 Select-String emphasis highlights spaces
R.append(rec('PS-25833-1', 25833, 'root_cause',
    'Select-String incorrectly highlights spaces (and trailing spaces) when the matching line is as long as the console window width or longer (>= [Console]::WindowWidth); minimal repro: \'mouse x \'.PadRight([Console]::WindowWidth) | Select-String mouse.',
    'The reporter saw Select-String highlighting blank sections of long lines from driverquery output, in both Windows Terminal and conhost (where the raw ANSI sequences ESC [7m SP ESC [0m are visible). mklement0 pinned it down: the bug surfaces when lines are as long as the console window is wide or longer, and goes away if you follow [Console]::WindowWidth with -1. The issue was closed as Resolution-Fixed; the fixing PR is not named in-thread. Note the separate long-standing bug #20898 (lack of ANSI/VT-sequence rendering when piping native-command output directly), which is avoided by enclosing the command in parentheses.',
    'resolved', 'high',
    'Root cause and minimal repro established by contributor mklement0.',
    [src('mklement0', 'CONTRIBUTOR', False, 25833, 3172574202)]))

# #25835 DISM cmdlets fail in Store (MSIX) PowerShell
R.append(rec('PS-25835-1', 25835, 'root_cause',
    'Get-WindowsCapability / Get-WindowsOptionalFeature -Online fail with "Class not registered" (0x80040154) in the Microsoft Store (MSIX) PowerShell package because the DISM module does not work there; they work with the MSI or .zip installation in 7.4, 7.5 and 7.6.',
    'The reporter saw the DISM cmdlets hang for ~80 seconds and then fail with COMException 0x80040154 "Class not registered" (the underlying DISM /Online /Get-Features command works, so it is the PowerShell module path, not DISM itself). daxian-dbw confirmed both cmdlets work in PowerShell 7.4, 7.5 and 7.6 with the MSI installation or the .zip package, and that it is a known issue (#13866) that the DISM module does not work in the MSIX PowerShell package installed from the Microsoft Store. The reporter agreed this is a duplicate of #13866 and closed it. Later commenters (2026-09) noted the issue persists and that PowerShell 7.7 drops the MSI installer, which makes the MSIX limitation more pressing — unresolved in-thread.',
    'known_limitation', 'high',
    'Known-issue status confirmed by maintainer daxian-dbw (MEMBER); the reporter agreed it duplicates #13866.',
    [src('daxian-dbw', 'MEMBER', True, 25835, 3215874299),
     src('0009-0009-1013-986X', 'NONE', False, 25835, 3215942352)]))

# #25836 Export-Csv hashtable with null values
R.append(rec('PS-25836-1', 25836, 'root_cause',
    'Export-Csv (and ConvertTo-Csv) throws NullReferenceException "Object reference not set to an instance of an object" when the input is a hashtable containing a $null value, because the null case was not handled when hashtable-to-CSV support was added in PS7.',
    'Repro: `@{\'a\'=$null} | Export-Csv .\\test.csv` fails in 7.5.2, while `[pscustomobject] @{\'a\'=$null} | ConvertTo-Csv` works. The Cmdlets WG discussed it: being able to export a hashtable to CSV is a relatively new feature in PS7 (not present in Windows PowerShell), and this looks like a bug where specifically the NULL scenario was not caught. The stack trace points at ExportCsvHelper.ConvertPSObjectToCSV. A community member volunteered to fix it and was told to grab the work; no fixing PR is named in-thread.',
    'known_limitation', 'high',
    'WG assessment stated by maintainer TobiasPSP (COLLABORATOR).',
    [src('TobiasPSP', 'COLLABORATOR', True, 25836, 3207085870)]))
R.append(rec('PS-25836-2', 25836, 'workaround',
    'To export a hashtable with $null values to CSV, cast it to [pscustomobject] first: [pscustomobject] @{\'a\' = $null} | Export-Csv.',
    'mklement0 demonstrated that the equivalent [pscustomobject] instance works correctly with both Export-Csv and ConvertTo-Csv.',
    'workaround_available', 'high',
    'Workaround demonstrated by contributor mklement0.',
    [src('mklement0', 'CONTRIBUTOR', False, 25836, 3166197875)]))

# #25841 Out-GridView -PassThru hang / filtering
R.append(rec('PS-25841-1', 25841, 'design_decision',
    'Out-GridView -PassThru blocking the caller until OK or Cancel is pressed is by design: without blocking there is no way to return the selected object to the caller, and the OK/Cancel buttons only appear with -PassThru or -OutputMode Single/Multiple.',
    'The reporter reopened #24749 claiming the shell hangs and that OK/Cancel buttons should not be required. mklement0 clarified: it is by design that Out-GridView -PassThru blocks until OK or Cancel is pressed, since there is no asynchronous mechanism to retrieve a result later (as jobs provide). The buttons show only when -PassThru or -OutputMode Single/Multiple is specified and are necessary to make or cancel a selection; without them the call is asynchronous and non-blocking. The reporter\'s claim of different behavior between client and server Windows was not reproduced; mklement0 offered a demo (`\'Look, Ma, no buttons!\' | Out-GridView` vs `... | Out-GridView -PassThru`) and invited a separate issue with a repro if a real discrepancy exists. A suggested improvement (close the window with ESC in the non-blocking case) would need a separate feature request.',
    'by_design', 'high',
    'By-design behavior explained by contributor mklement0.',
    [src('mklement0', 'CONTRIBUTOR', False, 25841, 3169246075)]))
R.append(rec('PS-25841-2', 25841, 'root_cause',
    'The Out-GridView Filter textbox not filtering in 7.5.x is a bug fixed by PR #25497, expected in 7.5.3; pressing Enter after typing in the Filter box hangs the session with -PassThru (and closes the dialog without -PassThru), which the fix may not cover.',
    'mklement0 recapped the actual bugs behind the confused report: (1) filtering via the Filter textbox is broken — no filtering occurs; (2) with -PassThru, typing in the Filter box then pressing Enter causes a real hang (session freezes); (3) without -PassThru, pressing Enter unexpectedly closes the dialog once something was typed in the Filter box. jborean93 confirmed the text-filtering bugfix is going to be in 7.5.3, which was not out yet, and said it fixes the text filtering issue from #24749 but he was not sure about the other problems.',
    'resolved', 'high',
    'Fix and release stated by maintainer jborean93 (COLLABORATOR).',
    [src('jborean93', 'COLLABORATOR', True, 25841, 3169308475),
     src('mklement0', 'CONTRIBUTOR', False, 25841, 3169246075)]))

# #25854 ConvertTo-Clixml decorates input objects
R.append(rec('PS-25854-1', 25854, 'root_cause',
    'ConvertTo-CliXml / Export-CliXml attach serialization-only NoteProperty members (e.g. ErrorCategory_Activity) to the input objects themselves, so a later Get-Member -View Extended shows extra members that were not there before.',
    'Repro: capture `$e = $Error[0]`, run `$null = $e | ConvertTo-CliXml`, and Get-Member -View Extended afterwards shows many additional NoteProperty members such as ErrorCategory_Activity. These are properties created for serializing ErrorRecord instances, but attaching them to the input objects is inappropriate. mklement0 guessed the behavior is generic but ErrorRecord is the only type he has come across; it goes back to Windows PowerShell.',
    'known_limitation', 'high',
    'Root cause described by contributor mklement0.',
    [src('mklement0', 'CONTRIBUTOR', False, 25854, 3183390651)]))
R.append(rec('PS-25854-2', 25854, 'design_decision',
    'The Cmdlets WG treats the CliXml decoration as a long-standing edge case with limited real-world impact: fixing it is arguably a bug fix, but it needs community discussion first on whether a code change is warranted, weighing breaking-change risk; the issue was marked Up-for-Grabs with no fix decided.',
    'iSazonov asked whether this is about the specific scenario or generic behavior and whether it is a breaking change. mklement0 argued it is a bug fix rather than a breaking change and unlikely to break existing code since the decoration happens on the caller (serializer) side, but agreed there is no strong real-world reason to fix it and it does not warrant an experimental feature. TobiasPSP relayed the WG position: many such wrapping/unwrapping and PSCustomObject artefacts exist from early on and mostly surface as surprise finds with limited impact, so the WG triages breaking-change risk and real-world impact first, and asked the community to discuss and conclude whether the issue mandates a code change before the WG spends meeting time on it. mklement0 agreed and suggested marking it Up-for-Grabs if the WG accepts the bug-fix assessment.',
    'known_limitation', 'high',
    'WG triage position stated by maintainer TobiasPSP (COLLABORATOR).',
    [src('TobiasPSP', 'COLLABORATOR', True, 25854, 3462433936)]))

# #25855 Debian 13 DSR (enhancement)
R.append(rec('PS-25855-1', 25855, 'known_limitation',
    'PowerShell 7.5.x cannot be installed on Debian 13 (Trixie) because its .deb depends on libicu74|72|71|70|69|68|67|66|65|63|60|57|55|52 while Trixie only ships libicu76; a Debian 13 x64 package is available for 7.7-preview.1 on packages.microsoft.com, with a 7.6 package planned.',
    'Multiple users reproduced the apt failure: `powershell depends on libicu74 | ... | libicu52; however: Package libicu74 is not installed ...` (Debian 13 only has libicu76). The fix that added libicu76 support is PR #26792. theJasonHelmick (maintainer) confirmed the x64 package is available on PMC for PowerShell 7.7-preview.1 and that a 7.6 package is planned in the near future. One commenter objected that the issue should not have been closed as completed until the package actually exists. See also #25865 for the same libicu dependency gap and its workarounds.',
    'known_limitation', 'high',
    'Package status confirmed by maintainer theJasonHelmick (COLLABORATOR); the dependency gap is demonstrated by many independent repro outputs.',
    [src('theJasonHelmick', 'COLLABORATOR', True, 25855, 4400949227),
     src('Lexorius', 'NONE', False, 25855, 3279035042)]))
R.append(rec('PS-25855-2', 25855, 'workaround',
    'Until an official Debian 13 package exists, install PowerShell 7.5.x on Trixie by manually installing an older libicu .deb (e.g. libicu72 from a Debian mirror) and then installing the PowerShell .deb with dpkg.',
    'kasini3000 posted a tested sequence (download libicu72_72.1-3_amd64.deb, dpkg -i it, then download and install powershell_7.5.2-1.deb_amd64.deb); cpressland cleaned it up to use an official Debian 12 mirror and warned to drop the SSH-config steps kasini3000 had bundled in (they are unrelated and modify sshd_config).',
    'workaround_available', 'medium',
    'Workaround posted as tested by kasini3000 and cleaned up by cpressland; both are NONE-association users with no maintainer confirmation.',
    [src('kasini3000', 'NONE', False, 25855, 3182676167),
     src('cpressland', 'NONE', False, 25855, 3232800562)]))

# #25856 CET shadow-stack assert on unpatched Windows
R.append(rec('PS-25856-1', 25856, 'answer',
    'PowerShell 7.5.x crashing at startup with CLR assert "AreShadowStacksEnabled() || UseSpecialUserModeApc()" is caused by running on an unpatched Windows 10 build; update Windows to a fully patched build.',
    'The reporter\'s 7.5.2 crashed immediately on a Lenovo ThinkBook (Ryzen 7 7730U, Windows 10 IoT Enterprise LTSC 21H2 build 10.0.19044.1288) with the .NET CLR assertion, while 7.4.2 worked; toggling CET/Hardware-enforced Stack Protection and installing the latest .NET 8 runtime made no difference. iSazonov pointed out the Windows build 10.0.19044.1288 is not a fully patched version. The reporter then said "its resolved now" (the specific update applied is not named in-thread). Note this is distinct from the SentinelOne startup crash in #24878 / #24863: here the cause is the unpatched OS, not a third-party agent. A later commenter reported the same issue and asked how it was resolved — the thread does not answer that.',
    'resolved', 'high',
    'Diagnosed by maintainer iSazonov (COLLABORATOR); the reporter confirmed it resolved.',
    [src('iSazonov', 'COLLABORATOR', True, 25856, 3182114915),
     src('ghost', 'NONE', False, 25856, 3182880419)]))

# #25859 TrimEnd trims a character set, not a suffix
R.append(rec('PS-25859-1', 25859, 'answer',
    'String.TrimEnd does not remove a suffix string: it removes all trailing occurrences of any character in the given set, so "Core.Cqrs.csproj".TrimEnd(\'.csproj\') also strips the "rs" of "Cqrs". To remove an exact suffix, test EndsWith and use Substring, or use -replace with an anchored pattern.',
    'jborean93 (maintainer) explained this is .NET behavior and PowerShell has no control over it: TrimEnd trims all the characters specified in the string regardless of order or count. To trim the exact sequence, use an EndsWith check in an if statement and then substring the string, or use regex -replace with the end marker (escaping regex characters like `.`). The reporter agreed and closed the issue. iRon7 linked a StackOverflow answer on using .TrimEnd() in PowerShell.',
    'resolved', 'high',
    'Explained by maintainer jborean93 (COLLABORATOR); the reporter agreed and closed the issue.',
    [src('jborean93', 'COLLABORATOR', True, 25859, 3183319052),
     src('denys-ananyin-simpligov', 'NONE', False, 25859, 3183512459)]))

# #25860 Debian/Ubuntu 7.5.2 packages missing
R.append(rec('PS-25860-1', 25860, 'root_cause',
    'The PowerShell 7.5.2 deb packages were missing from packages.microsoft.com (Ubuntu 22.04/24.04 and Debian) because of a release-pipeline issue; the packages were uploaded on 2025-08-25.',
    'apt showed powershell 7.5.1 as the latest and explicit `apt-get install powershell=7.5.2-1.deb` failed because the package could not be found. daxian-dbw apologized for the late response and explained the packages were not uploaded correctly due to a release pipeline issue, which was resolved, and the v7.5.2 packages had been uploaded to packages.microsoft.com. The reporter also asked what can be done to avoid the same issue in the next release; that question was not answered in-thread. Same root cause as #25790 and #25794.',
    'resolved', 'high',
    'Root cause and fix confirmed by maintainer daxian-dbw (MEMBER).',
    [src('daxian-dbw', 'MEMBER', True, 25860, 3221579207)]))
R.append(rec('PS-25860-2', 25860, 'workaround',
    'As a stopgap while the 7.5.2 debs were missing from the repo, download the .deb from the GitHub release and install it manually with dpkg -i.',
    'kasini3000 suggested downloading powershell_7.5.2-1.deb_amd64.deb from the GitHub release and installing it with dpkg -i (plus an offline batch-install script for multiple machines). The reporter replied that this would be a manual workaround but the expected solution is `sudo apt upgrade -y`; nobody in-thread confirmed the manual install worked.',
    'workaround_available', 'low',
    'Unverified community suggestion by a NONE-association user; the reporter did not confirm it.',
    [src('kasini3000', 'NONE', False, 25860, 3184569924)]))

# #25863 Command Not Found feature
R.append(rec('PS-25863-1', 25863, 'root_cause',
    'The WinGet command-not-found feedback provider stopped returning suggestions because of a performance regression: it now needs 600ms+ (about 1s for 7zip) while PowerShell uses a 300ms timeout for feedback providers.',
    'The reporter found that in 7.5.2, mistyped or uninstalled commands (ffmpeg, yt-dlp, ripgrep, powertoys) produced no install suggestions. daxian-dbw diagnosed a perf regression in the WinGet feedback provider: PowerShell has been using a 300ms timeout, which worked when the Microsoft.WinGet.CommandNotFound module was current, but now most commands in the repro need 600ms+ for the provider to return results. He opened microsoft/winget-command-not-found#24 and said PowerShell may need to increase the timeout to 1000ms as a short-term solution. The reporter confirmed this was not the problem he originally reported, but was glad it led to finding the timeout issue.',
    'known_limitation', 'high',
    'Root cause diagnosed by maintainer daxian-dbw (MEMBER).',
    [src('daxian-dbw', 'MEMBER', True, 25863, 3215526429)]))
R.append(rec('PS-25863-2', 25863, 'design_decision',
    'By design, the built-in PSCommandNotFoundSuggestion feature (stable in 7.5) only fuzzy-suggests installed commands for typos; install suggestions for missing tools come from the separate Microsoft.WinGet.CommandNotFound module, which must be imported, and depend on the experimental PSFeedbackProvider feature.',
    'daxian-dbw clarified the two separate mechanisms: PSCommandNotFoundSuggestion only suggests installed commands with fuzzy search on the typed name (for typos), shown under [General Feedback]; the PowerToys Command Not Found utility is the Microsoft.WinGet.CommandNotFound module, which implements a WinGet feedback provider that searches WinGet packages and suggests installation, shown under [Windows Package Manager - WinGet]. The `powertoys` documentation example does not work without that module being imported. Its functionality depends on the PSFeedbackProvider experimental feature. On Ubuntu, the command-not-found Gallery module can be used for native-command suggestions.',
    'by_design', 'high',
    'Design clarification given by maintainer daxian-dbw (MEMBER).',
    [src('daxian-dbw', 'MEMBER', True, 25863, 3221104549)]))

# #25865 Debian 13 libicu dependency
R.append(rec('PS-25865-1', 25865, 'root_cause',
    'PowerShell 7.5.x .deb cannot install on Debian 13 (Trixie) because it depends on libicu74|72|71|70|69|68|67|66|65|63|60|57|55|52 while Trixie only ships libicu76; the libicu76 fix (PR #25866) was not backported to 7.5 because .NET 9 only supported Debian 12, so Debian 13 support arrives with 7.6.0-preview.5 on .NET 10.',
    'The reporter documented the apt solver failure in detail; the .deb\'s dependency list has no installable choice on Trixie. RichardSlater noted the fix is the same as earlier PR #24324 (which added libicu74): add libicu76 to the dependency list. daxian-dbw confirmed the fix #25866 was not backported to the 7.5 branch because PowerShell v7.5 is on .NET 9.0, which only supports Debian 12, while 7.6.0-preview.5 is on .NET 10, which supports Debian 13. Update: rzippo later noted the .NET 9 supported-OS table was updated on 2026-10-28 to list Debian 13; daxian-dbw replied he had no idea why the supported OS for .NET 9 suddenly changed, and Scetrov reported testing .NET 9 on Trixie with libicu76 without issues — whether a 7.5 backport will now be reconsidered is unresolved in-thread. The binary itself runs fine on Trixie; only the .deb dependency metadata blocks installation.',
    'known_limitation', 'high',
    'Root cause and backport decision explained by maintainer daxian-dbw (MEMBER).',
    [src('daxian-dbw', 'MEMBER', True, 25865, 3452658229),
     src('RichardSlater', 'CONTRIBUTOR', False, 25865, 3284542793)]))
R.append(rec('PS-25865-2', 25865, 'workaround',
    'On Debian 13, install PowerShell 7.5.x by creating a dummy libicu74 package with equivs that Provides: libicu74, then install PowerShell from the bookworm (Debian 12) Microsoft repository; the real libicu76 library is used at runtime.',
    'Steffen70 posted the dummy-package control file (Package: libicu74, Version: 74, Provides: libicu74, Architecture: all, no files) and reported installing PowerShell via apt from the bookworm repo then works flawlessly on Debian 13. jsf9k confirmed using this method (with the release .deb instead of the repo package) to update an Ansible role.',
    'workaround_available', 'medium',
    'Workaround posted by Steffen70 and confirmed in use by jsf9k; both are NONE-association users, no maintainer confirmation.',
    [src('Steffen70', 'NONE', False, 25865, 3200879279),
     src('jsf9k', 'NONE', False, 25865, 3254175526)]))
R.append(rec('PS-25865-3', 25865, 'workaround',
    'On Debian 13, install the PowerShell .deb with dpkg --ignore-depends=libicu74 (after installing libicu76), then edit /var/lib/dpkg/status to replace the libicu dependency list with libicu76 so apt works again afterwards.',
    'Anunakin reported `sudo apt install libicu76` followed by `sudo dpkg --ignore-depends=libicu74 -i powershell_7.5.2-1.deb_amd64.deb` solved it for him. Hashbrown777 warned that you must then edit /var/lib/dpkg/status (find the powershell entry and replace the libicu74|... list with libicu76 on the Depends: line) and run `sudo apt-get -f install`, otherwise apt will complain the dependency is missing and refuse to install anything else. justinmbyrne confirmed this sorted it for him, noting you can prepend `libicu76 |` to the existing dependency list to keep the other entries intact.',
    'workaround_available', 'medium',
    'Workaround confirmed working by three independent NONE-association users (Anunakin, Hashbrown777, justinmbyrne).',
    [src('Anunakin', 'NONE', False, 25865, 3246310093),
     src('Hashbrown777', 'NONE', False, 25865, 3327211874),
     src('justinmbyrne', 'NONE', False, 25865, 3675257634)]))
R.append(rec('PS-25865-4', 25865, 'workaround',
    'On Debian 13, install an older libicu .deb manually (e.g. libicu72 from a Debian mirror, or a libicu74 .deb from a third-party build) and then install the PowerShell .deb with dpkg.',
    'kasini3000 posted a sequence downloading libicu72_72.1-3_amd64.deb from a Peking University Debian mirror and then the PowerShell .deb; scibotaru posted a similar sequence using a libicu74_74.2-2_amd64.deb from a third-party GitHub release and said "Works with an older version of libicu74". Neither was confirmed by the reporter, and the third-party libicu build is not an official package — treat it as a stopgap.',
    'workaround_available', 'low',
    'Workarounds posted by NONE-association users; scibotaru self-reports it works, but neither was confirmed by the reporter or a maintainer.',
    [src('kasini3000', 'NONE', False, 25865, 3217254456),
     src('scibotaru', 'NONE', False, 25865, 3225782839)]))
R.append(rec('PS-25865-5', 25865, 'workaround',
    'On Debian 13, install PowerShell via Snap (snap install powershell --classic), which handles dependencies separately from APT; run it with snap run powershell.',
    'fdcastel noted Snap handles dependencies apart from the APT system and installs PowerShell 7.5.4 as of the comment date; vand3rlinden confirmed it works on Debian 13 (run with `snap run powershell`, after restarting the shell so /snap/bin is on PATH).',
    'workaround_available', 'medium',
    'Workaround confirmed by two NONE-association users (fdcastel, vand3rlinden).',
    [src('fdcastel', 'NONE', False, 25865, 3451467395),
     src('vand3rlinden', 'NONE', False, 25865, 3649832399)]))

# #25869 Start-Job call depth
R.append(rec('PS-25869-1', 25869, 'answer',
    'Start-Job gives a much smaller maximum call depth than a direct run because the job script runs on top of the whole remoting stack, which consumes many frames of the 10MB thread stack; measured ~9110 direct vs ~1298 in Start-Job.',
    'The reporter measured about 4700 direct vs about 100 in a job on Windows PowerShell 5.1. mklement0 reproduced a smaller but still surprising discrepancy on PS 7.6.0-preview.4 (about 6.7x) and said it should either be fixed or documented if a technical constraint makes it unavoidable. daxian-dbw explained that with Start-Job the script runs on top of the whole remoting stack, which takes up lots of frames in the thread stack, so it is much easier to reach the 10MB thread-stack limit; his measurements: 9110 running directly, 1298 with Start-Job, 8845 with Start-ThreadJob.',
    'by_design', 'high',
    'Explained by maintainer daxian-dbw (MEMBER), with the discrepancy independently reproduced by contributor mklement0.',
    [src('daxian-dbw', 'MEMBER', True, 25869, 3215890970),
     src('mklement0', 'CONTRIBUTOR', False, 25869, 3192881421)]))
R.append(rec('PS-25869-2', 25869, 'workaround',
    'For deeply recursive script blocks, use Start-ThreadJob instead of Start-Job: it avoids the remoting stack overhead and reaches nearly the direct-run call depth (~8845 vs ~9110, compared with ~1298 for Start-Job).',
    'Measured by daxian-dbw in the same test as the Start-Job numbers. Note the reporter\'s environment was Windows PowerShell 5.1; this repo covers PowerShell 7, and mklement0 reproduced the discrepancy on 7.6.0-preview.4.',
    'workaround_available', 'high',
    'Alternative measured and stated by maintainer daxian-dbw (MEMBER).',
    [src('daxian-dbw', 'MEMBER', True, 25869, 3215890970)]))

json.dump(R, open('/home/hatch/workspace/powershell-kb/data/knowledge_full_batch_25.json', 'w'), ensure_ascii=False, indent=2)
print('records written:', len(R))
print('issues covered:', len({r['issue_number'] for r in R}))
