using Elwark.Contracts.Common.V1;
using Elwark.Contracts.Identity.Messaging.V1;
using Google.Protobuf;
using Google.Protobuf.WellKnownTypes;

if (args.Length != 2)
    throw new ArgumentException("Usage: write|verify <message-file>");

if (args[0] == "write")
{
    var request = new EnqueueMessageRequest
    {
        AccountId = new AccountId { Value = "9007199254740993" },
        IdempotencyKey = "folio/fixture/1",
        ScheduledAt = new Timestamp { Seconds = 1795910400, Nanos = 123456000 },
        Email = new EmailContent
        {
            Subject = "Folio license",
            Text = "Your license is ready.",
            Html = "<p>Your license is ready.</p>"
        }
    };
    File.WriteAllBytes(args[1], request.ToByteArray());
}
else if (args[0] == "verify")
{
    var request = EnqueueMessageRequest.Parser.ParseFrom(File.ReadAllBytes(args[1]));
    if (request.AccountId.Value != "9007199254740993" || request.IdempotencyKey != "folio/fixture/1" ||
        request.ScheduledAt is null || request.ScheduledAt.Seconds != 1795910400 ||
        request.ScheduledAt.Nanos != 123456000 ||
        request.ContentCase != EnqueueMessageRequest.ContentOneofCase.Email ||
        request.Email.Subject != "Folio license" || request.Email.Text != "Your license is ready." ||
        !request.Email.HasHtml || request.Email.Html != "<p>Your license is ready.</p>")
        throw new InvalidDataException("Cross-language semantic contract mismatch.");
}
else
    throw new ArgumentException("Unknown smoke operation.");

Console.WriteLine(".NET contract smoke passed.");
