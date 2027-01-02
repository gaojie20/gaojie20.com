// Each array is in v0.2.1, v0.3, FIH order. Single explanations apply to all recorded answers.
const json='Keys, values and types match the target.';
const notes={
 B01:'Preserves departure ten minutes ago.',
 B02:'Keeps the request for an exchange and the purchase yesterday.',
 B03:'Asking when to depart loses the question about how soon departure is possible. Scored strictly.',
 B04:['The listener is “me”. Making that person the beneficiary of help adds information.',null,'Tom told the speaker about his willingness to help. Keeping the English name is acceptable.'],
 B05:['Preserves the speaker’s interpretation of the sign.',null,'A personal judgment became a statement of possibility.'],
 B06:['Retains the report and its recipient.',null,'The recipient “me” is missing. Scored strictly.'],
 B07:'Yesterday, absence from school and the tag question are preserved.',
 B08:'Accepted as a close rendering of never wanting to try.',
 B09:'Preserves the forecast, snow and tomorrow.',
 B10:'The English source says “bought”. The beneficiary and action are correct even though the reference says “brought”.',
 B11:'The source leaves the date and tense implicit. Being away in the afternoon is acceptable.',
 B12:'Leaving school and age seventeen are preserved.',
 B13:'The speaker, listener and desire for divorce are correct.',
 B14:['The request to guess is lost. “Told me” becomes “told you”.',null,'The request to guess becomes a direct question.'],
 B15:'Preserves going there yesterday.',
 B16:'Taking turns is correct. The Chinese does not specify tense.',
 B17:'Tomorrow is Sunday.',
 B18:['Keeps the purchase and six yards of cloth. The source does not require a dress specifically.',null,'Six yards becomes six meters.'],
 T03:['Only lists colors and destinations. Delivery and retention are missing.','Delivers the blue box to room 203 in building B and leaves the red box at reception.','Adds conditional instructions to leave or return boxes.'],
 U3:['Collection became permission for each person to buy.','Preserves collection, two tickets and Friday after 6 pm without adding a per-person condition.','Accepted the wording for collecting two tickets after 6 pm on Friday.'],
 T06:['Preserves person, Friday, after 10 am, gate A and two badges.',null,'The morning qualification is missing.'],
 L11:['Facts survived but “before” was expressed twice.','Preserves the person, gate B, ticket count and Monday before 4 pm.','Accepted exit B for gate B under the existing rubric. A stricter distinction would fail.'],
 T04:['Keeps the condition, local save and prohibition on upload despite awkward syntax.',null,'Keeps the condition, local save and prohibition on upload.'],
 X04:[json,null,'Fails strict JSON parsing.'],
 T01:'Preserves the change to Thursday at 3:30 pm and the warning against arriving early.',
 T02:'Correct last train, time, platform 6 and exclusion of platform 9.',
 T05:'Twelve shipped yesterday, seven today and three still unsent.',
 X01:'Exact match for N3-862.',X02:'Exact match for B117.',X03:json,
 N01:'Exact match for 未知.',N02:'Exact match for UNKNOWN.',J11:json,J12:json
};
export function englishReason(row){
 const note=notes[row.case];
 if(!note)throw new Error('Missing explanation '+row.case);
 return typeof note==='string'?note:note[['v021','sem3','ref'].indexOf(row.route)]??note[0];
}
