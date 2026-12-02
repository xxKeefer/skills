# persona-readability: comments, made-up reasons and markers

17. **A made-up reason for an existing pattern (Change Requested).** A *why* comment the diff adds to code it didn't write, giving a rationale nothing in the diff, the ticket, or the history supports. A wrong reason is worse than none: the next reader trusts it. Remove it unless the PR description or a linked source shows the reason.
19. **`NOTE:`/`TODO:`/`FIXME:` on something unremarkable (Nit).** A marker on an ordinary comment dilutes the ones that flag something real. Drop the marker.
